"""Quality profiling and reconciliation for ATP3 UFS-2.

This module profiles source files without fitting predictive parameters. It preserves
raw values and emits explicit join, unit, missingness and balance diagnostics.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from gaiagenesis.core.errors import ModelInputError

DATASET_ID = "OPENEI-689"
EXPECTED_CSV_FILES = (
    "harvestdata.apr032014.ka32.csv",
    "summary.combined.apr032014.ka32.csv",
    "instrumentation.apr032014.ka32.csv",
    "instrumentation.daily.apr032014.ka32.csv",
    "weather.apr032014.ka32.csv",
    "weather.daily.apr032014.ka32.csv",
    "atp3ufs2composition.csv",
)
UNIQUE_COLUMNS = (
    "SiteID", "ExperimentID", "StrainID", "PondID", "TreatmentID",
    "SourceID", "BatchID", "Tracking.ID",
)
KEY_COLUMNS = {
    "harvestdata.apr032014.ka32.csv": (
        "SiteID", "ExperimentID", "StrainID", "SourceID", "BatchID",
        "Date", "PondID", "TreatmentID", "Harvest.",
    ),
    "summary.combined.apr032014.ka32.csv": (
        "SiteID", "ExperimentID", "PondID", "DateTime", "SourceID",
        "BatchID", "Analytical.Sample.ID", "Tracking.ID",
    ),
    "instrumentation.apr032014.ka32.csv": ("SiteID", "ExperimentID", "PondID", "DateTime"),
    "instrumentation.daily.apr032014.ka32.csv": ("SiteID", "ExperimentID", "PondID", "Date"),
    "weather.apr032014.ka32.csv": ("SiteID", "ExperimentID", "DateTime"),
    "weather.daily.apr032014.ka32.csv": ("SiteID", "ExperimentID", "Date"),
    "atp3ufs2composition.csv": ("Tracking.ID",),
}
DATE_FORMATS = (
    "%m/%d/%Y %H:%M:%S", "%m/%d/%Y %H:%M",
    "%m-%d-%Y %H:%M:%S", "%m-%d-%Y %H:%M",
    "%m/%d/%Y", "%m-%d-%Y",
    "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
)


def _missing(value: Any) -> bool:
    return value is None or str(value).strip().upper() in {"", "NA", "N/A", "NAN", "NULL", "NONE"}


def _number(value: Any) -> float | None:
    if _missing(value):
        return None
    try:
        number = float(str(value).strip())
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _datetime(value: Any) -> datetime | None:
    if _missing(value):
        return None
    text = str(value).strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    return None


def _date_token(value: Any) -> str:
    parsed = _datetime(value)
    return parsed.date().isoformat() if parsed else ""


def _pond_token(value: Any) -> str:
    text = "" if value is None else str(value).strip()
    if text.lower() == "inoc":
        return "INOC"
    if text.startswith("P") and text[1:].isdigit():
        return text[1:]
    return text


def _csv_profile(path: Path, file_name: str, manifest_record: dict[str, Any]) -> dict[str, Any]:
    missing: dict[str, int] = defaultdict(int)
    numeric: dict[str, dict[str, float]] = {}
    unique: dict[str, set[str]] = defaultdict(set)
    seen_keys: set[tuple[str, ...]] = set()
    seen_rows: set[tuple[str, ...]] = set()
    date_ranges: dict[str, dict[str, str]] = {}
    row_count = 0
    blank_rows = 0
    duplicate_keys = 0
    exact_duplicate_rows = 0
    headers: list[str] = []

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        if not headers:
            raise ModelInputError(f"CSV has no header row: {file_name}")
        key_columns = KEY_COLUMNS.get(file_name, ())
        for row in reader:
            if not any(not _missing(value) for value in row.values()):
                blank_rows += 1
                continue
            row_count += 1
            values = tuple("" if row.get(column) is None else str(row.get(column)) for column in headers)
            if values in seen_rows:
                exact_duplicate_rows += 1
            else:
                seen_rows.add(values)

            for column in headers:
                value = row.get(column)
                if _missing(value):
                    missing[column] += 1
                else:
                    text = str(value).strip()
                    if column in UNIQUE_COLUMNS and len(unique[column]) < 5000:
                        unique[column].add(text)
                    number = _number(value)
                    if number is not None:
                        stats = numeric.setdefault(column, {"n": 0, "min": number, "max": number, "sum": 0.0})
                        stats["n"] += 1
                        stats["min"] = min(stats["min"], number)
                        stats["max"] = max(stats["max"], number)
                        stats["sum"] += number
                    if column.lower() in {"date", "datetime"} or column.upper() == "DATETIME":
                        parsed = _datetime(value)
                        if parsed:
                            current = date_ranges.setdefault(column, {"min": parsed.isoformat(sep=" "), "max": parsed.isoformat(sep=" "), "parsed": "0"})
                            if parsed.isoformat(sep=" ") < current["min"]:
                                current["min"] = parsed.isoformat(sep=" ")
                            if parsed.isoformat(sep=" ") > current["max"]:
                                current["max"] = parsed.isoformat(sep=" ")
                            current["parsed"] = str(int(current["parsed"]) + 1)

            if key_columns and all(not _missing(row.get(column)) for column in key_columns):
                key = tuple(str(row.get(column)).strip() for column in key_columns)
                if key in seen_keys:
                    duplicate_keys += 1
                else:
                    seen_keys.add(key)

    missingness = {
        column: {
            "missing": missing.get(column, 0),
            "missing_pct": round(100 * missing.get(column, 0) / row_count, 3) if row_count else 0.0,
        }
        for column in headers
    }
    numeric_summary = {
        column: {
            "n": int(stats["n"]),
            "min": stats["min"],
            "max": stats["max"],
            "mean": stats["sum"] / stats["n"],
        }
        for column, stats in numeric.items()
        if stats["n"] >= max(5, int(row_count * 0.05))
    }
    unique_summary = {column: sorted(values)[:100] for column, values in unique.items()}
    return {
        "file_name": file_name,
        "bytes": manifest_record["bytes"],
        "sha256": manifest_record["sha256"],
        "raw_csv_records_excluding_header": row_count + blank_rows,
        "nonblank_data_rows": row_count,
        "fully_blank_rows": blank_rows,
        "column_count": len(headers),
        "columns": headers,
        "missingness": missingness,
        "numeric_summary": numeric_summary,
        "unique_values": unique_summary,
        "date_ranges": date_ranges,
        "duplicate_key_count": duplicate_keys,
        "exact_duplicate_row_count": exact_duplicate_rows,
        "duplicate_key_columns": list(KEY_COLUMNS.get(file_name, ())),
    }


def _harvest_reconciliation(dataset_dir: Path) -> dict[str, Any]:
    path = dataset_dir / "harvestdata.apr032014.ka32.csv"
    count = 0
    max_abs = 0.0
    sum_abs = 0.0
    over_tolerance = 0
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if not any(not _missing(value) for value in row.values()):
                continue
            volume = _number(row.get("Harvest.Vol..L."))
            concentration = _number(row.get("AFDW..g.L."))
            reported_mass = _number(row.get("AFDW..g."))
            if volume is None or concentration is None or reported_mass is None:
                continue
            difference = abs(volume * concentration - reported_mass)
            count += 1
            max_abs = max(max_abs, difference)
            sum_abs += difference
            if difference > 1e-6:
                over_tolerance += 1
    return {
        "n": count,
        "equation": "AFDW_g = Harvest.Vol_L × AFDW_g_per_L",
        "tolerance_g": 1e-6,
        "max_absolute_difference_g": max_abs,
        "mean_absolute_difference_g": sum_abs / count if count else None,
        "rows_over_tolerance": over_tolerance,
        "status": "PASS" if count and over_tolerance == 0 else "REVIEW",
    }


def _harvest_summary_join(dataset_dir: Path) -> dict[str, Any]:
    harvest_path = dataset_dir / "harvestdata.apr032014.ka32.csv"
    summary_path = dataset_dir / "summary.combined.apr032014.ka32.csv"

    def key(row: dict[str, str], is_summary: bool) -> tuple[str, ...]:
        return (
            row.get("SiteID", ""),
            row.get("SourceID", ""),
            row.get("BatchID", ""),
            _pond_token(row.get("PondID", "")),
            _date_token(row.get("DateTime" if is_summary else "Date", "")),
            row.get("TreatmentID", ""),
            row.get("Harvest.", ""),
        )

    summary_by_key: dict[tuple[str, ...], dict[str, str]] = {}
    with summary_path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if _missing(row.get("Harvest.")):
                continue
            if not all(key(row, True)):
                continue
            summary_by_key[key(row, True)] = row

    matched = 0
    unmatched = 0
    diffs = {column: {"n": 0, "max_abs": 0.0, "sum_abs": 0.0} for column in ("Harvest.Vol..L.", "AFDW..g.L.", "AFDW..g.")}
    with harvest_path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if not any(not _missing(value) for value in row.values()):
                continue
            summary_row = summary_by_key.get(key(row, False))
            if summary_row is None:
                unmatched += 1
                continue
            matched += 1
            for column, stats in diffs.items():
                left, right = _number(row.get(column)), _number(summary_row.get(column))
                if left is not None and right is not None:
                    difference = abs(left - right)
                    stats["n"] += 1
                    stats["max_abs"] = max(stats["max_abs"], difference)
                    stats["sum_abs"] += difference
    return {
        "harvest_file_rows_matched": matched,
        "harvest_file_rows_unmatched": unmatched,
        "summary_harvest_key_count": len(summary_by_key),
        "join_key": ["SiteID", "SourceID", "BatchID", "normalized PondID", "calendar date", "TreatmentID", "Harvest."],
        "field_comparison": {
            column: {
                "n": stats["n"],
                "max_absolute_difference": stats["max_abs"],
                "mean_absolute_difference": stats["sum_abs"] / stats["n"] if stats["n"] else None,
            }
            for column, stats in diffs.items()
        },
        "status": "PASS" if matched == len(summary_by_key) and unmatched == 0 else "REVIEW",
    }


def _composition_join(dataset_dir: Path) -> dict[str, Any]:
    summary_path = dataset_dir / "summary.combined.apr032014.ka32.csv"
    composition_path = dataset_dir / "atp3ufs2composition.csv"
    summary_by_tracking: dict[str, dict[str, str]] = {}
    summary_tracking: set[str] = set()
    with summary_path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            tracking = str(row.get("Tracking.ID") or "").strip()
            if not _missing(tracking):
                summary_tracking.add(tracking)
                summary_by_tracking.setdefault(tracking, row)
    composition_tracking: set[str] = set()
    matched = 0
    mismatch = defaultdict(int, {
        name: 0 for name in (
            "SiteID", "StrainID", "SourceID", "BatchID",
            "normalized_PondID", "raw_PondID_format", "Analytical.Sample.ID",
        )
    })
    composition_experiment_ids: set[str] = set()
    with composition_path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            tracking = str(row.get("Tracking.ID") or "").strip()
            if _missing(tracking):
                continue
            composition_tracking.add(tracking)
            summary = summary_by_tracking.get(tracking)
            if summary is None:
                continue
            matched += 1
            for name, comp_col, summary_col in (
                ("SiteID", "SiteID", "SiteID"),
                ("StrainID", "StrainID", "StrainID"),
                ("SourceID", "SourceID", "SourceID"),
                ("BatchID", "BatchID", "BatchID"),
            ):
                if row.get(comp_col, "") != summary.get(summary_col, ""):
                    mismatch[name] += 1
            if _pond_token(row.get("PondID")) != _pond_token(summary.get("PondID")):
                mismatch["normalized_PondID"] += 1
            if row.get("PondID", "") != summary.get("PondID", ""):
                mismatch["raw_PondID_format"] += 1
            if row.get("Analytical.Sample.ID.x", "") != summary.get("Analytical.Sample.ID", ""):
                mismatch["Analytical.Sample.ID"] += 1
            if row.get("ExperimentID"):
                composition_experiment_ids.add(row["ExperimentID"])
    summary_experiment_ids = set()
    with summary_path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("ExperimentID"):
                summary_experiment_ids.add(row["ExperimentID"])
    return {
        "join_key": "Tracking.ID",
        "summary_unique_tracking_ids": len(summary_tracking),
        "composition_unique_tracking_ids": len(composition_tracking),
        "composition_rows_matched": matched,
        "composition_ids_unmatched": len(composition_tracking - summary_tracking),
        "summary_ids_without_composition": len(summary_tracking - composition_tracking),
        "field_mismatch_counts": dict(mismatch),
        "summary_experiment_ids": sorted(summary_experiment_ids),
        "composition_experiment_ids": sorted(composition_experiment_ids),
        "experiment_id_discrepancy": sorted(summary_experiment_ids) != sorted(composition_experiment_ids),
        "status": "PASS_WITH_SOURCE_IDENTIFIER_FORMAT_WARNINGS" if matched == len(composition_tracking) else "REVIEW",
    }


def _efficiency_reconciliation(dataset_dir: Path) -> dict[str, Any]:
    path = dataset_dir / "summary.combined.apr032014.ka32.csv"
    specs = {
        "nitrate": ("NO3.supplied.g", "NO3.utilized.g", "NO3.efficiency.."),
        "phosphorus": ("P.supplied.g", "P.utilized.g", "P.efficiency.."),
    }
    output: dict[str, Any] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if any(not _missing(v) for v in row.values())]
    for label, (supplied_col, utilized_col, efficiency_col) in specs.items():
        supplied_count = utilized_count = efficiency_count = complete = zero_supply = positive_supply = 0
        errors: list[float] = []
        for row in rows:
            supplied = _number(row.get(supplied_col))
            utilized = _number(row.get(utilized_col))
            efficiency = _number(row.get(efficiency_col))
            supplied_count += supplied is not None
            utilized_count += utilized is not None
            efficiency_count += efficiency is not None
            if supplied is None or utilized is None or efficiency is None:
                continue
            complete += 1
            if supplied == 0:
                zero_supply += 1
                errors.append(abs(efficiency))
            else:
                positive_supply += 1
                errors.append(abs(efficiency - (utilized / supplied * 100)))
        output[label] = {
            "supplied_numeric_rows": supplied_count,
            "utilized_numeric_rows": utilized_count,
            "efficiency_numeric_rows": efficiency_count,
            "complete_triplets": complete,
            "zero_supply_rows": zero_supply,
            "positive_supply_rows": positive_supply,
            "max_absolute_formula_error_percentage_points": max(errors) if errors else None,
            "mean_absolute_formula_error_percentage_points": sum(errors) / len(errors) if errors else None,
            "interpretation": "Source-reported formula is reproducible; supplied/utilized masses are not independently reconstructed from primary dosing and volume records.",
        }
    return output


def _summary_qc(dataset_dir: Path, profile: dict[str, Any]) -> dict[str, Any]:
    path = dataset_dir / "summary.combined.apr032014.ka32.csv"
    rules = {
        "negative_nitrate_concentration": ("NO3.mg.L", lambda value: value < 0),
        "negative_np_ratio": ("N.P.ratio", lambda value: value < 0),
        "np_ratio_above_100": ("N.P.ratio", lambda value: value > 100),
        "negative_ash_percentage": ("Ash", lambda value: value < 0),
        "negative_nitrate_rsd": ("NO3.PCT.RSD", lambda value: value < 0),
        "dry_weight_rsd_above_100": ("DW.RSD", lambda value: value > 100),
        "ash_free_dry_weight_rsd_above_100": ("AFDW.RSD", lambda value: value > 100),
        "evaporation_rate_above_20_cm_day": ("Evaporation.Rate.cm.day", lambda value: value > 20),
    }
    counts = {name: 0 for name in rules}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if not any(not _missing(value) for value in row.values()):
                continue
            for name, (column, predicate) in rules.items():
                value = _number(row.get(column))
                if value is not None and predicate(value):
                    counts[name] += 1
    missingness = profile["files"]["summary.combined.apr032014.ka32.csv"]["missingness"]
    fields = (
        "NO3.mg.L", "P.mg.L", "NH4.mg.L", "OD680",
        "NO3.supplied.g", "NO3.utilized.g", "P.supplied.g", "P.utilized.g",
    )
    return {
        "rows": profile["files"]["summary.combined.apr032014.ka32.csv"]["nonblank_data_rows"],
        "fully_blank_rows": profile["files"]["summary.combined.apr032014.ka32.csv"]["fully_blank_rows"],
        "exact_duplicate_rows": profile["files"]["summary.combined.apr032014.ka32.csv"]["exact_duplicate_row_count"],
        "duplicate_key_rows": profile["files"]["summary.combined.apr032014.ka32.csv"]["duplicate_key_count"],
        "selected_field_missing_pct": {column: missingness.get(column, {}).get("missing_pct") for column in fields},
        "anomaly_counts": counts,
    }


def _instrumentation_qc(dataset_dir: Path, profile: dict[str, Any]) -> dict[str, Any]:
    path = dataset_dir / "instrumentation.apr032014.ka32.csv"
    count = par_missing = 0
    out_of_range = {"pH_outside_0_14": 0, "DO_mg_L_negative": 0, "DO_mg_L_above_20": 0, "DO_percent_saturation_above_200": 0, "conductivity_above_1000": 0}
    by_pond: dict[str, dict[str, int]] = defaultdict(lambda: {"rows": 0, "par_missing": 0})
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if not any(not _missing(v) for v in row.values()):
                continue
            count += 1
            pond = row.get("PondID") or "UNKNOWN"
            by_pond[pond]["rows"] += 1
            if _missing(row.get("PAR (umol.m2.s)")):
                par_missing += 1
                by_pond[pond]["par_missing"] += 1
            ph = _number(row.get("pH"))
            do = _number(row.get("DO (mg.L)"))
            do_sat = _number(row.get("DO (%sat)"))
            cond = _number(row.get("Cond (mS.cm)"))
            if ph is not None and (ph < 0 or ph > 14):
                out_of_range["pH_outside_0_14"] += 1
            if do is not None and do < 0:
                out_of_range["DO_mg_L_negative"] += 1
            if do is not None and do > 20:
                out_of_range["DO_mg_L_above_20"] += 1
            if do_sat is not None and do_sat > 200:
                out_of_range["DO_percent_saturation_above_200"] += 1
            if cond is not None and cond > 1000:
                out_of_range["conductivity_above_1000"] += 1
    numeric = profile["files"]["instrumentation.apr032014.ka32.csv"]["numeric_summary"]
    pH = numeric.get("pH", {})
    do = numeric.get("DO (mg.L)", {})
    do_sat = numeric.get("DO (%sat)", {})
    conductivity = numeric.get("Cond (mS.cm)", {})
    return {
        "rows": count,
        "par_missing_rows": par_missing,
        "par_missing_pct": 100 * par_missing / count if count else None,
        "par_missing_by_pond": {
            pond: {
                "rows": values["rows"],
                "par_missing": values["par_missing"],
                "par_missing_pct": 100 * values["par_missing"] / values["rows"] if values["rows"] else None,
            }
            for pond, values in sorted(by_pond.items())
        },
        "pH_numeric_min_max": [pH.get("min"), pH.get("max")],
        "DO_mg_L_numeric_min_max": [do.get("min"), do.get("max")],
        "DO_percent_saturation_numeric_min_max": [do_sat.get("min"), do_sat.get("max")],
        "conductivity_numeric_min_max": [conductivity.get("min"), conductivity.get("max")],
        "conductivity_unit_review_required": bool(conductivity and conductivity.get("max", 0) > 1000),
        "out_of_range_counts": out_of_range,
        "interpretation": "PAR is pond-limited; conductivity magnitude conflicts with the mS/cm header and must not be silently rescaled; DO and pH extremes require sensor/QC review.",
    }


def profile_ufs2_dataset(
    *,
    raw_dir: str | Path = "data/raw/research",
) -> dict[str, Any]:
    raw_root = Path(raw_dir)
    manifest_path = raw_root / "retrieval_manifest.json"
    if not manifest_path.is_file():
        raise ModelInputError(f"Retrieval manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    records = [record for record in manifest.get("records", []) if record.get("dataset_id") == DATASET_ID]
    if len(records) != 14:
        raise ModelInputError(f"Expected 14 OPENEI-689 manifest records; found {len(records)}.")
    by_name = {record["file_name"]: record for record in records}
    if len(by_name) != 14:
        raise ModelInputError("OPENEI-689 manifest contains duplicate file names.")

    verified_files = []
    for record in records:
        path = Path(record["path"])
        if not path.is_absolute():
            path = Path.cwd() / path
        if not path.is_file():
            raise ModelInputError(f"Raw source file is missing: {path}")
        payload = path.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        if len(payload) != record["bytes"] or digest != record["sha256"]:
            raise ModelInputError(f"Raw source hash/size mismatch: {path}")
        verified_files.append({
            "file_name": record["file_name"],
            "bytes": len(payload),
            "sha256": digest,
            "license": record.get("license", "CC-BY-4.0"),
        })

    dataset_dir = raw_root / DATASET_ID
    file_profiles = {}
    for file_name in EXPECTED_CSV_FILES:
        record = by_name.get(file_name)
        if record is None:
            raise ModelInputError(f"Expected UFS-2 CSV missing from manifest: {file_name}")
        path = Path(record["path"])
        if not path.is_absolute():
            path = Path.cwd() / path
        file_profiles[file_name] = _csv_profile(path, file_name, record)

    profile: dict[str, Any] = {
        "dataset_id": DATASET_ID,
        "title": "ATP3 Unified Field Study 2 (UFS-2)",
        "organism": "Nannochloropsis oceanica KA32",
        "source_url": "https://data.openei.org/submissions/689",
        "catalogue_url": "https://catalog.data.gov/dataset/unified-field-study-2-ufs-2",
        "license": "CC-BY-4.0",
        "status": "PROFILED_NOT_CALIBRATED",
        "retrieval": {
            "file_count": len(verified_files),
            "total_bytes": sum(item["bytes"] for item in verified_files),
            "all_sha256_verified": True,
            "provider_per_file_checksums_published": False,
            "files": verified_files,
        },
        "files": file_profiles,
    }
    profile["harvest_mass_reconciliation"] = _harvest_reconciliation(dataset_dir)
    profile["harvest_to_summary_join"] = _harvest_summary_join(dataset_dir)
    profile["composition_to_summary_join"] = _composition_join(dataset_dir)
    profile["provider_nutrient_efficiency_formula_check"] = _efficiency_reconciliation(dataset_dir)
    profile["summary_qc"] = _summary_qc(dataset_dir, profile)
    profile["instrumentation_qc"] = _instrumentation_qc(dataset_dir, profile)

    summary = file_profiles["summary.combined.apr032014.ka32.csv"]
    instrumentation = file_profiles["instrumentation.apr032014.ka32.csv"]
    composition = file_profiles["atp3ufs2composition.csv"]
    findings = []
    if summary["fully_blank_rows"]:
        findings.append({"code": "SUMMARY_CONTAINS_FULLY_BLANK_RECORDS", "count": summary["fully_blank_rows"], "severity": "DATA_QC"})
    if summary["exact_duplicate_row_count"]:
        findings.append({"code": "SUMMARY_EXACT_DUPLICATE_ROWS", "count": summary["exact_duplicate_row_count"], "severity": "DATA_QC"})
    if instrumentation["exact_duplicate_row_count"]:
        findings.append({"code": "INSTRUMENTATION_EXACT_DUPLICATE_ROWS", "count": instrumentation["exact_duplicate_row_count"], "severity": "DATA_QC"})
    if profile["composition_to_summary_join"]["experiment_id_discrepancy"]:
        findings.append({"code": "COMPOSITION_EXPERIMENT_ID_MISMATCH", "summary_ids": profile["composition_to_summary_join"]["summary_experiment_ids"], "composition_ids": profile["composition_to_summary_join"]["composition_experiment_ids"], "severity": "JOIN_REVIEW"})
    if profile["instrumentation_qc"]["conductivity_unit_review_required"]:
        findings.append({"code": "CONDUCTIVITY_UNIT_SCALE_SUSPECT", "raw_header": "Cond (mS.cm)", "raw_range": profile["instrumentation_qc"]["conductivity_numeric_min_max"], "action": "Preserve raw values; verify provider unit before conversion.", "severity": "UNIT_REVIEW"})
    if profile["instrumentation_qc"]["par_missing_pct"] is not None and profile["instrumentation_qc"]["par_missing_pct"] > 80:
        findings.append({"code": "PAR_COVERAGE_LIMITED", "missing_pct": profile["instrumentation_qc"]["par_missing_pct"], "severity": "COVERAGE_LIMIT"})
    if profile["summary_qc"]["selected_field_missing_pct"].get("NH4.mg.L") == 100.0 and profile["summary_qc"]["selected_field_missing_pct"].get("OD680") == 100.0:
        findings.append({"code": "AMMONIUM_AND_OD680_UNAVAILABLE", "severity": "CAPABILITY_LIMIT"})
    if any(profile["summary_qc"]["anomaly_counts"].values()):
        findings.append({"code": "SUMMARY_NONPHYSICAL_OR_EXTREME_VALUES", "counts": profile["summary_qc"]["anomaly_counts"], "severity": "DATA_QC"})
    if any(profile["instrumentation_qc"]["out_of_range_counts"].values()):
        findings.append({"code": "INSTRUMENTATION_SENSOR_RANGE_REVIEW", "counts": profile["instrumentation_qc"]["out_of_range_counts"], "severity": "SENSOR_QC"})
    profile["qc_findings"] = findings
    profile["scientific_limits"] = [
        "One strain (KA32) and outdoor pond systems only; not direct underwater PBR or PCC 7942 calibration.",
        "DO is a concentration/saturation state, not oxygen evolution or gas-transfer flux.",
        "No direct CO2 gas flux is present in this dataset.",
        "Provider-supplied/utilized N/P masses are source-reported derived values; the efficiency ratio can be reproduced, but primary dosing and reservoir-volume terms are not independently closed here.",
        "PAR is pond-limited and largely missing; do not impute it across ponds.",
        "Conductivity values conflict in scale with the mS/cm header; retain source units until verified.",
    ]
    return profile


def render_ufs2_markdown(profile: dict[str, Any]) -> str:
    lines = [
        "# ATP3 UFS-2 Dataset Profile and QC Receipt",
        "",
        f"- Dataset: {profile['title']}",
        f"- Organism: {profile['organism']}",
        f"- Status: **{profile['status']}**",
        f"- Retrieved files: {profile['retrieval']['file_count']} ({profile['retrieval']['total_bytes']:,} bytes); all local SHA-256 checks verified.",
        "- Provider per-file checksums: not published in the OpenEI inventory; local SHA-256 values are recorded in the retrieval manifest.",
        "",
        "## File profiles",
        "",
        "| File | Nonblank rows | Blank rows | Columns | Exact duplicate rows | Duplicate key rows |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, item in profile["files"].items():
        lines.append(
            f"| {name} | {item['nonblank_data_rows']:,} | {item['fully_blank_rows']:,} | {item['column_count']} | {item['exact_duplicate_row_count']:,} | {item['duplicate_key_count']:,} |"
        )
    harvest = profile["harvest_mass_reconciliation"]
    join = profile["harvest_to_summary_join"]
    comp = profile["composition_to_summary_join"]
    instr = profile["instrumentation_qc"]
    lines.extend([
        "",
        "## Reconciliation results",
        "",
        f"- Harvest dry mass identity: {harvest['status']}; n={harvest['n']}; maximum absolute residual {harvest['max_absolute_difference_g']:.8g} g for AFDW mass = harvest volume × AFDW concentration.",
        f"- Harvest-to-summary join: {join['status']}; {join['harvest_file_rows_matched']}/{join['harvest_file_rows_matched'] + join['harvest_file_rows_unmatched']} harvest rows matched using site/source/batch/pond/date/treatment/harvest.",
        f"- Composition-to-summary join: {comp['status']}; {comp['composition_rows_matched']}/{comp['composition_unique_tracking_ids']} composition records matched by Tracking.ID; {comp['summary_ids_without_composition']} summary tracking IDs have no composition record.",
        f"- Composition ExperimentID values: {', '.join(comp['composition_experiment_ids'])}; summary ExperimentID values: {', '.join(comp['summary_experiment_ids'])}. Preserve the discrepancy; do not join on ExperimentID.",
        f"- PAR missingness in instrumentation: {instr['par_missing_pct']:.2f}% across {instr['rows']:,} records.",
        f"- Conductivity raw range under header Cond (mS.cm): {instr['conductivity_numeric_min_max']}; unit-scale review required={instr['conductivity_unit_review_required']}.",
        f"- Instrumentation pH range: {instr['pH_numeric_min_max']}; DO range: {instr['DO_mg_L_numeric_min_max']} mg/L; DO saturation: {instr['DO_percent_saturation_numeric_min_max']}%. Out-of-range counts: {instr['out_of_range_counts']}.",
        "",
        "## Nutrient-summary consistency",
        "",
        f"- Nitrate efficiency: {profile['provider_nutrient_efficiency_formula_check']['nitrate']['complete_triplets']} complete triplets, {profile['provider_nutrient_efficiency_formula_check']['nitrate']['positive_supply_rows']} positive-supply rows; maximum formula error {profile['provider_nutrient_efficiency_formula_check']['nitrate']['max_absolute_formula_error_percentage_points']:.4f} percentage points.",
        f"- Phosphorus efficiency: {profile['provider_nutrient_efficiency_formula_check']['phosphorus']['complete_triplets']} complete triplets, {profile['provider_nutrient_efficiency_formula_check']['phosphorus']['positive_supply_rows']} positive-supply rows; maximum formula error {profile['provider_nutrient_efficiency_formula_check']['phosphorus']['max_absolute_formula_error_percentage_points']:.4f} percentage points.",
        "- These checks reproduce the provider's efficiency arithmetic; they do not independently reconstruct nutrient supply or utilization masses.",
        f"- Summary field missingness: NH4={profile['summary_qc']['selected_field_missing_pct'].get('NH4.mg.L')}%, OD680={profile['summary_qc']['selected_field_missing_pct'].get('OD680')}%, nitrate concentration={profile['summary_qc']['selected_field_missing_pct'].get('NO3.mg.L')}%, phosphate concentration={profile['summary_qc']['selected_field_missing_pct'].get('P.mg.L')}%.",
        f"- Summary anomaly counts: {profile['summary_qc']['anomaly_counts']}.",
        "",
        "## QC findings",
        "",
    ])
    if profile["qc_findings"]:
        for finding in profile["qc_findings"]:
            lines.append(f"- **{finding['code']}** ({finding['severity']}): {finding.get('count', finding.get('missing_pct', finding.get('raw_range', 'see JSON receipt')))}")
    else:
        lines.append("- No automated findings.")
    lines.extend(["", "## Scientific limits", ""])
    lines.extend(f"- {item}" for item in profile["scientific_limits"])
    lines.extend([
        "",
        "## Promotion decision",
        "",
        "This dataset is suitable for an exploratory open-pond KA32 harvest/operations and sensor-QC module. The harvest mass identity and cross-file joins provide measurable data-integrity checks. It is **not calibrated or validated** for the coupled GAIAGENESIS biosphere, nutrient closure, oxygen evolution, or underwater PBR operation.",
        "",
    ])
    return "\n".join(lines)


def write_ufs2_profile(profile: dict[str, Any], output_dir: str | Path) -> dict[str, str]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    json_path = output / "quality_report.json"
    markdown_path = output / "quality_report.md"
    json_path.write_text(json.dumps(profile, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    markdown_path.write_text(render_ufs2_markdown(profile), encoding="utf-8")
    return {"json": str(json_path), "markdown": str(markdown_path)}
