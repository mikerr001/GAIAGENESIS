"""Reproducible analysis of BCO-DMO Series 4A CCMP1629 observations.

The first model is an empirical, categorical treatment-response surface for
specific growth rate derived from cell-concentration time series. It is not a
mechanistic physiology model and is not transferable to PCC 7942.
"""
from __future__ import annotations

import csv
import json
import math
import os
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.research.dataset_ingestion import verify_retrieval_manifest
from gaiagenesis.verification.parameter_fit import fit_bounded_least_squares

SERIES4A_FILES = {
    "BCODMO-806998": "4A_pH.csv",
    "BCODMO-807010": "4A_DIC.csv",
    "BCODMO-807026": "4A_nuts.csv",
    "BCODMO-807327": "4A_size_abund.csv",
    "BCODMO-807402": "4A_CHN_Chl.csv",
    "BCODMO-808174": "4a_photophys_raw.csv",
}
IRRADIANCE_VALUES = {"SOI": 50.0, "OI": 230.0, "EI": 600.0}
HOLDOUT_TUBES = {"SOI": "T1", "OI": "T4", "EI": "T6"}
LC3_TIME_INTERVAL_TOLERANCE_SECONDS = 0.25


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise ModelInputError(f"CSV has no header: {path}")
            return list(reader.fieldnames), list(reader)
    except OSError as exc:
        raise ModelInputError(f"Unable to read research CSV {path}: {exc}") from exc


def _numeric(value: Any, label: str) -> float:
    if value is None or str(value).strip().lower() in {"", "nd", "na", "nan", "null"}:
        raise ModelInputError(f"{label} is missing or non-numeric.")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ModelInputError(f"{label} is not numeric: {value!r}") from exc
    if not math.isfinite(number):
        raise ModelInputError(f"{label} must be finite.")
    return number


def inspect_series4a(raw_dir: str | Path) -> dict:
    root = Path(raw_dir)
    verification = verify_retrieval_manifest(root)
    manifest = json.loads((root / "retrieval_manifest.json").read_text(encoding="utf-8"))
    manifest_records = {item["dataset_id"]: item for item in manifest["records"]}
    reports = []
    for dataset_id, filename in SERIES4A_FILES.items():
        record = manifest_records.get(dataset_id)
        if record is None:
            raise ModelInputError(f"Required Series 4A source is absent from retrieval manifest: {dataset_id}")
        path = root / dataset_id / filename
        if record["file_name"] != filename:
            raise ModelInputError(f"Unexpected raw filename for {dataset_id}: {record['file_name']}")
        columns, rows = _read_csv(path)
        if not rows:
            raise ModelInputError(f"Dataset {dataset_id} contains no observations.")
        missing = {
            column: sum(
                row.get(column) is None or row.get(column, "").strip().lower() in {"", "nd", "na", "nan", "null"}
                for row in rows
            )
            for column in columns
        }
        duplicates = len(rows) - len({tuple(row.get(column, "") for column in columns) for row in rows})
        reports.append({
            "dataset_id": dataset_id,
            "file_name": filename,
            "row_count": len(rows),
            "column_count": len(columns),
            "columns": columns,
            "missing_by_column": missing,
            "exact_duplicate_rows": duplicates,
            "sha256": record["sha256"],
            "license": record["license"],
            "doi": record["doi"],
        })
    return {
        "schema_version": "gaiagenesis.series4a-quality-report/1.0",
        "raw_files_verified": verification["checked_count"],
        "records": reports,
        "limitations": [
            "Missing-value tokens are reported, not imputed.",
            "Exact duplicate rows are counted, not automatically removed.",
            "Different Series 4A tables have different sampling granularity; no blind row-wise join is performed.",
            "The dataset organism is Synechococcus elongatus CCMP1629, not PCC 7942.",
        ],
    }


def derive_tube_growth_rates(raw_dir: str | Path) -> list[dict]:
    path = Path(raw_dir) / "BCODMO-807327" / SERIES4A_FILES["BCODMO-807327"]
    columns, rows = _read_csv(path)
    required = {"CO2", "Temperature", "Irradiance", "Tube", "Phase", "Day", "Concentration"}
    if not required.issubset(columns):
        raise ModelInputError("Cell abundance dataset is missing required columns: " + ", ".join(sorted(required - set(columns))))
    grouped: dict[tuple[int, float, str, str], list[tuple[float, float]]] = defaultdict(list)
    for index, row in enumerate(rows, start=2):
        if row["Phase"].strip() != "Experiment":
            continue
        irradiance = row["Irradiance"].strip()
        tube = row["Tube"].strip()
        # BCO-DMO includes non-reactor "Media" rows in the Experiment phase.
        # Exclude them explicitly; they are not individual tube trajectories.
        if tube not in {f"T{number}" for number in range(1, 9)} or irradiance not in IRRADIANCE_VALUES:
            continue
        co2 = int(_numeric(row["CO2"], f"row {index}.CO2"))
        temperature = _numeric(row["Temperature"], f"row {index}.Temperature")
        day = _numeric(row["Day"], f"row {index}.Day")
        concentration = _numeric(row["Concentration"], f"row {index}.Concentration")
        if irradiance not in IRRADIANCE_VALUES:
            raise ModelInputError(f"Unknown irradiance category at row {index}: {irradiance}")
        if concentration <= 0:
            raise ModelInputError(f"Cell concentration must be positive at row {index}.")
        grouped[(co2, temperature, irradiance, tube)].append((day, concentration))
    results = []
    for (co2, temperature, irradiance, tube), samples in sorted(grouped.items()):
        samples.sort(key=lambda item: item[0])
        days = [item[0] for item in samples]
        concentrations = [item[1] for item in samples]
        if days != [0.0, 1.0, 2.0, 3.0]:
            raise ModelInputError(
                f"Expected one Experiment-phase observation on days 0,1,2,3 for "
                f"CO2={co2}, T={temperature}, {irradiance}, tube={tube}; got {days}."
            )
        log_values = [math.log(value) for value in concentrations]
        mean_day = sum(days) / len(days)
        mean_log = sum(log_values) / len(log_values)
        sxx = sum((day - mean_day) ** 2 for day in days)
        slope = sum((days[i] - mean_day) * (log_values[i] - mean_log) for i in range(len(days))) / sxx
        intercept = mean_log - slope * mean_day
        residuals = [log_values[i] - (intercept + slope * days[i]) for i in range(len(days))]
        sse = sum(value * value for value in residuals)
        sst = sum((value - mean_log) ** 2 for value in log_values)
        r_squared = 1.0 if sst == 0 and sse == 0 else (0.0 if sst == 0 else 1.0 - sse / sst)
        results.append({
            "co2_ppm": co2,
            "temperature_c": temperature,
            "irradiance_category": irradiance,
            "irradiance_umol_m2_s": IRRADIANCE_VALUES[irradiance],
            "tube": tube,
            "n_timepoints": len(samples),
            "mu_day_inverse": slope,
            "log_linear_r_squared": r_squared,
            "concentration_day0_cells_ml": concentrations[0],
            "concentration_day3_cells_ml": concentrations[-1],
            "holdout": tube == HOLDOUT_TUBES[irradiance],
        })
    if len(results) != 64:
        raise ModelInputError(f"Expected 64 experimental tube trajectories; derived {len(results)}.")
    return results


def derive_lc3_quantum_yields(raw_dir: str | Path) -> tuple[list[dict], dict, list[dict]]:
    """Reconstruct LC3 quantum-yield metrics from the 51-point raw traces.

    Each curve contains dark-adapted F0/Fm followed by seven 60-second
    actinic phases. The last Ft observation and following Fm' pulse are used
    for the instrument-defined light-adapted quantum yield.
    """
    path = Path(raw_dir) / "BCODMO-808174" / SERIES4A_FILES["BCODMO-808174"]
    columns, rows = _read_csv(path)
    required = {"CO2", "Time", "Temp", "Phase", "Day", "Tube", "Irradiance", "fluor"}
    if not required.issubset(columns):
        raise ModelInputError("Raw LC3 dataset is missing required columns: " + ", ".join(sorted(required - set(columns))))
    tube_light = {
        **{f"T{number}": "SOI" for number in (1, 2, 3)},
        **{f"T{number}": "OI" for number in (4, 5)},
        **{f"T{number}": "EI" for number in (6, 7, 8)},
    }
    grouped: dict[tuple[int, float, str, int, str, str], list[tuple[float, float]]] = defaultdict(list)
    for index, row in enumerate(rows, start=2):
        tube = (row.get("Tube") or "").strip()
        irradiance = (row.get("Irradiance") or "").strip()
        if tube not in tube_light or irradiance not in IRRADIANCE_VALUES:
            continue
        if irradiance != tube_light[tube]:
            raise ModelInputError(f"Tube/irradiance mismatch in LC3 data at row {index}: {tube}/{irradiance}.")
        co2 = int(_numeric(row["CO2"], f"LC3 row {index}.CO2"))
        temperature = _numeric(row["Temp"], f"LC3 row {index}.Temp")
        day = int(_numeric(row["Day"], f"LC3 row {index}.Day"))
        time_us = _numeric(row["Time"], f"LC3 row {index}.Time")
        fluorescence = _numeric(row["fluor"], f"LC3 row {index}.fluor")
        grouped[(co2, temperature, row["Phase"].strip(), day, tube, irradiance)].append((time_us, fluorescence))
    result_rows = []
    qymax_values = []
    qy_values = []
    negative_qy_count = 0
    for key, samples in sorted(grouped.items()):
        co2, temperature, phase, day, tube, irradiance = key
        samples.sort(key=lambda item: item[0])
        if len(samples) != 51:
            raise ModelInputError(
                f"Expected 51 LC3 samples for CO2={co2}, T={temperature}, {phase}, day={day}, tube={tube}; got {len(samples)}."
            )
        times = [item[0] for item in samples]
        values = [item[1] for item in samples]
        if any(times[i] <= times[i - 1] for i in range(1, len(times))):
            raise ModelInputError(f"LC3 time must be strictly increasing for tube {tube}, day {day}.")
        expected_intervals_seconds = [0.8] + [9.2, 10.0, 10.0, 10.0, 10.0, 10.0, 0.8] * 7
        for interval_index in range(len(times) - 1):
            observed_interval = (times[interval_index + 1] - times[interval_index]) / 1_000_000.0
            expected_interval = expected_intervals_seconds[interval_index]
            if abs(observed_interval - expected_interval) > LC3_TIME_INTERVAL_TOLERANCE_SECONDS:
                raise ModelInputError(
                    f"LC3 pulse schedule mismatch for tube {tube}, day {day}, interval {interval_index}: "
                    f"expected about {expected_interval}s, observed {observed_interval}s."
                )
        f0, fm = values[0], values[1]
        if fm <= 0:
            raise ModelInputError(f"Dark-adapted Fm must be positive for tube {tube}, day {day}.")
        qymax = (fm - f0) / fm
        qymax_values.append(qymax)
        for phase_index, light in enumerate((10, 20, 50, 100, 300, 500, 1000), start=1):
            ft_index = 2 + (phase_index - 1) * 7 + 5
            fm_index = ft_index + 1
            ft, fm_light = values[ft_index], values[fm_index]
            if fm_light <= 0:
                raise ModelInputError(f"Light-adapted Fm must be positive for tube {tube}, day {day}, LC3 phase {phase_index}.")
            qy_light = (fm_light - ft) / fm_light
            qy_values.append(qy_light)
            negative = qy_light < 0
            negative_qy_count += int(negative)
            result_rows.append({
                "co2_ppm": co2,
                "temperature_c": temperature,
                "sample_phase": phase,
                "day": day,
                "tube": tube,
                "incubation_irradiance_category": irradiance,
                "dark_adapted_f0": f0,
                "dark_adapted_fm": fm,
                "qymax_fv_fm": qymax,
                "lc3_phase_index": phase_index,
                "actinic_irradiance_umol_m2_s": light,
                "light_adapted_ft": ft,
                "light_adapted_fm": fm_light,
                "qy_light": qy_light,
                "ft_time_microseconds": times[ft_index],
                "fm_time_microseconds": times[fm_index],
                "negative_qy_flag": negative,
            })
    if len(grouped) != 256 or len(result_rows) != 1792:
        raise ModelInputError(f"Expected 256 complete LC3 curves / 1792 phase records; got {len(grouped)}/{len(result_rows)}.")
    aggregate_groups: dict[tuple, list[float]] = defaultdict(list)
    for item in result_rows:
        aggregate_key = (
            item["co2_ppm"], item["temperature_c"], item["sample_phase"], item["day"],
            item["incubation_irradiance_category"], item["actinic_irradiance_umol_m2_s"],
        )
        aggregate_groups[aggregate_key].append(item["qy_light"])
    group_response_rows = []
    for key, values in sorted(aggregate_groups.items()):
        mean = sum(values) / len(values)
        variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1) if len(values) > 1 else 0.0
        group_response_rows.append({
            "co2_ppm": key[0],
            "temperature_c": key[1],
            "sample_phase": key[2],
            "day": key[3],
            "incubation_irradiance_category": key[4],
            "actinic_irradiance_umol_m2_s": key[5],
            "sample_count": len(values),
            "mean_qy_light": mean,
            "sample_sd_qy_light": math.sqrt(variance),
            "min_qy_light": min(values),
            "max_qy_light": max(values),
        })
    summary = {
        "curve_count": len(grouped),
        "phase_record_count": len(result_rows),
        "treatment_light_group_count": len(group_response_rows),
        "actinic_light_levels_umol_m2_s": [10, 20, 50, 100, 300, 500, 1000],
        "qymax_range": [min(qymax_values), max(qymax_values)],
        "qy_light_range": [min(qy_values), max(qy_values)],
        "negative_qy_light_records": negative_qy_count,
        "negative_values_preserved": True,
        "interpretation": "PSII quantum-yield measurements derived from the instrument's documented LC3 pulse sequence; not direct oxygen evolution or carbon fixation rates.",
        "limitations": [
            "LC3 sequence is reconstructed from the 51 ordered records per sample curve: F0, Fm, then seven groups of six Ft observations plus one Fm_Ln pulse.",
            "No ETR or absolute photosynthesis rate is calculated because sample absorptance and required instrument calibration are not supplied here.",
            "Negative quantum-yield values are retained and flagged rather than clamped or silently removed.",
        ],
    }
    return result_rows, summary, group_response_rows


def _response_features(record: dict) -> dict[str, float]:
    return {
        "temperature_28_offset": float(record["temperature_c"] == 28.0),
        "temperature_36_offset": float(record["temperature_c"] == 36.0),
        "temperature_44_offset": float(record["temperature_c"] == 44.0),
        "irradiance_OI_offset": float(record["irradiance_category"] == "OI"),
        "irradiance_EI_offset": float(record["irradiance_category"] == "EI"),
        "co2_1000_offset": float(record["co2_ppm"] == 1000),
    }


def _response_prediction(record: dict, parameters: dict[str, float]) -> float:
    features = _response_features(record)
    return parameters["intercept"] + sum(parameters[name] * value for name, value in features.items())


def _metrics(observed: list[float], predicted: list[float]) -> dict:
    if not observed or len(observed) != len(predicted):
        raise ModelInputError("Metrics require equal non-empty observation and prediction arrays.")
    residuals = [predicted[i] - observed[i] for i in range(len(observed))]
    mean_observed = sum(observed) / len(observed)
    sst = sum((value - mean_observed) ** 2 for value in observed)
    sse = sum(value * value for value in residuals)
    return {
        "n": len(observed),
        "bias": sum(residuals) / len(residuals),
        "mae": sum(abs(value) for value in residuals) / len(residuals),
        "rmse": math.sqrt(sse / len(residuals)),
        "r_squared": None if sst == 0 else 1.0 - sse / sst,
    }


def fit_ccmp1629_empirical_growth_response(growth_rates: list[dict]) -> dict:
    if len(growth_rates) < 20:
        raise ModelInputError("At least 20 tube growth-rate observations are required.")
    training = [item for item in growth_rates if not item["holdout"]]
    holdout = [item for item in growth_rates if item["holdout"]]
    if len(training) != 40 or len(holdout) != 24:
        raise ModelInputError(f"Unexpected replicate split: training={len(training)}, holdout={len(holdout)}.")
    parameter_specs = [
        {"parameter_id": "intercept", "initial": 0.5, "lower": 0.0, "upper": 3.0},
        {"parameter_id": "temperature_28_offset", "initial": 0.0, "lower": -2.0, "upper": 2.0},
        {"parameter_id": "temperature_36_offset", "initial": 0.0, "lower": -2.0, "upper": 2.0},
        {"parameter_id": "temperature_44_offset", "initial": 0.0, "lower": -2.0, "upper": 2.0},
        {"parameter_id": "irradiance_OI_offset", "initial": 0.0, "lower": -2.0, "upper": 2.0},
        {"parameter_id": "irradiance_EI_offset", "initial": 0.0, "lower": -2.0, "upper": 2.0},
        {"parameter_id": "co2_1000_offset", "initial": 0.0, "lower": -2.0, "upper": 2.0},
    ]
    result = fit_bounded_least_squares(
        [item["mu_day_inverse"] for item in training],
        lambda parameters: [_response_prediction(item, parameters) for item in training],
        parameter_specs,
        max_iterations=500,
        tolerance=1e-10,
    )
    parameters = result["parameters"]
    train_observed = [item["mu_day_inverse"] for item in training]
    train_predicted = [_response_prediction(item, parameters) for item in training]
    holdout_observed = [item["mu_day_inverse"] for item in holdout]
    holdout_predicted = [_response_prediction(item, parameters) for item in holdout]
    predictions = [
        {
            "co2_ppm": item["co2_ppm"],
            "temperature_c": item["temperature_c"],
            "irradiance_category": item["irradiance_category"],
            "tube": item["tube"],
            "observed_mu_day_inverse": item["mu_day_inverse"],
            "predicted_mu_day_inverse": _response_prediction(item, parameters),
            "residual_day_inverse": _response_prediction(item, parameters) - item["mu_day_inverse"],
            "partition": "HOLDOUT_REPLICATE" if item["holdout"] else "CALIBRATION",
        }
        for item in growth_rates
    ]
    return {
        "schema_version": "gaiagenesis.ccmp1629-empirical-growth-fit/1.0",
        "model_id": "CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1",
        "organism": "Synechococcus elongatus CCMP1629",
        "response_variable": "apparent specific growth rate from log-linear cell concentration slope",
        "response_unit": "day^-1",
        "fit_status": result["fit_status"],
        "fit_parameters": parameters,
        "parameter_bounds": parameter_specs,
        "identifiability": result["identifiability"],
        "calibration_metrics": _metrics(train_observed, train_predicted),
        "holdout_metrics": _metrics(holdout_observed, holdout_predicted),
        "split": {
            "method": "DETERMINISTIC_WITHIN_EXPERIMENT_TUBE_REPLICATE_HOLDOUT",
            "holdout_tubes_by_irradiance": HOLDOUT_TUBES,
            "calibration_n": len(training),
            "holdout_n": len(holdout),
            "independent_experiment_validation": False,
        },
        "predictions": predictions,
        "maturity_assignment": "NONE",
        "interpretation": "Empirical additive treatment response over the observed Series 4A factor levels only.",
        "limitations": [
            "This is a categorical empirical response surface, not a mechanistic growth-kinetics model.",
            "Specific growth rates are derived from four daily cell-concentration observations per tube.",
            "Replicate holdout is an internal development diagnostic, not independent experiment validation.",
            "No extrapolation beyond 20, 28, 36 and 44 C; 50, 230 and 600 umol photons m-2 s-1; and 410/1000 ppm CO2.",
            "Parameters apply only to Synechococcus elongatus CCMP1629 under the Series 4A artificial-seawater culture protocol.",
            "No transfer to PCC 7942 and no mapping to canonical O2 or crop nutrient fluxes is permitted.",
        ],
    }


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.parent.is_symlink() or path.is_symlink():
        raise ModelInputError(f"Refusing symlink in analysis output path: {path}")
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        handle.write(content)
    os.replace(temp, path)


def analyze_bcodmo_series4a(
    raw_dir: str | Path = "data/raw/research",
    output_dir: str | Path = "data/processed/research/bcodmo-series4a",
) -> dict:
    quality = inspect_series4a(raw_dir)
    growth_rates = derive_tube_growth_rates(raw_dir)
    fit = fit_ccmp1629_empirical_growth_response(growth_rates)
    lc3_rows, lc3_summary, lc3_group_rows = derive_lc3_quantum_yields(raw_dir)
    output = Path(output_dir)
    if output.exists() and output.is_symlink():
        raise ModelInputError("Analysis output directory must not be a symlink.")
    _atomic_write(output / "series4a_quality_report.json", json.dumps(quality, indent=2, sort_keys=True) + "\n")
    _atomic_write(output / "ccmp1629_empirical_growth_fit.json", json.dumps(fit, indent=2, sort_keys=True) + "\n")
    _atomic_write(output / "ccmp1629_lc3_summary.json", json.dumps(lc3_summary, indent=2, sort_keys=True) + "\n")
    lc3_fields = list(lc3_rows[0])
    from io import StringIO
    lc3_buffer = StringIO()
    lc3_writer = csv.DictWriter(lc3_buffer, fieldnames=lc3_fields, lineterminator="\n")
    lc3_writer.writeheader()
    lc3_writer.writerows(lc3_rows)
    _atomic_write(output / "ccmp1629_lc3_quantum_yields.csv", lc3_buffer.getvalue())
    group_fields = list(lc3_group_rows[0])
    group_buffer = StringIO()
    group_writer = csv.DictWriter(group_buffer, fieldnames=group_fields, lineterminator="\n")
    group_writer.writeheader()
    group_writer.writerows(lc3_group_rows)
    _atomic_write(output / "ccmp1629_lc3_group_response.csv", group_buffer.getvalue())
    fields = list(growth_rates[0])
    from io import StringIO
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(growth_rates)
    _atomic_write(output / "ccmp1629_tube_growth_rates.csv", buffer.getvalue())
    return {
        "quality_report": str(output / "series4a_quality_report.json"),
        "growth_fit": str(output / "ccmp1629_empirical_growth_fit.json"),
        "growth_rates": str(output / "ccmp1629_tube_growth_rates.csv"),
        "lc3_quantum_yields": str(output / "ccmp1629_lc3_quantum_yields.csv"),
        "lc3_group_response": str(output / "ccmp1629_lc3_group_response.csv"),
        "lc3_summary": lc3_summary,
        "dataset_rows": {record["dataset_id"]: record["row_count"] for record in quality["records"]},
        "growth_rate_trajectories": len(growth_rates),
        "fit_status": fit["fit_status"],
        "holdout_metrics": fit["holdout_metrics"],
    }
