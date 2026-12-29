from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.research.bcodmo_series4a import (
    derive_tube_growth_rates,
    fit_ccmp1629_empirical_growth_response,
    inspect_series4a,
)


def _write_growth_fixture(root: Path):
    dataset = root / "BCODMO-807327"
    dataset.mkdir(parents=True)
    path = dataset / "4A_size_abund.csv"
    fields = ["CO2", "Temperature", "Irradiance", "Tube", "Phase", "Day", "Concentration"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for co2 in (410, 1000):
            for temp in (20, 28, 36, 44):
                for irr, tubes in (("SOI", ("T1", "T2", "T3")), ("OI", ("T4", "T5")), ("EI", ("T6", "T7", "T8"))):
                    mu = 0.45 + (0.10 if temp == 28 else 0.0) + (0.25 if irr == "OI" else 0.15 if irr == "EI" else 0.0) - (0.03 if co2 == 1000 else 0.0)
                    for tube in tubes:
                        for day in range(4):
                            writer.writerow({
                                "CO2": co2, "Temperature": temp, "Irradiance": irr,
                                "Tube": tube, "Phase": "Experiment", "Day": day,
                                "Concentration": 100000 * math.exp(mu * day),
                            })
        for day in range(4):
            writer.writerow({
                "CO2": 410, "Temperature": 20, "Irradiance": "SOI",
                "Tube": "T1", "Phase": "Acclimation", "Day": day,
                "Concentration": 90000 * math.exp(0.4 * day),
            })
        writer.writerow({
            "CO2": 410, "Temperature": "nd", "Irradiance": "nd",
            "Tube": "Media", "Phase": "Experiment", "Day": 0,
            "Concentration": 5000,
        })
    payload = path.read_bytes()
    import hashlib
    (root / "retrieval_manifest.json").write_text(json.dumps({
        "schema_version": "gaiagenesis.research-data-retrieval/1.0",
        "records": [{
            "dataset_id": "BCODMO-807327", "file_name": "4A_size_abund.csv",
            "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
        }],
    }), encoding="utf-8")
    return path


def test_derive_tube_growth_rates_uses_experiment_phase_only(tmp_path):
    _write_growth_fixture(tmp_path)
    rates = derive_tube_growth_rates(tmp_path)
    assert len(rates) == 64
    assert all(item["n_timepoints"] == 4 for item in rates)
    assert all(item["mu_day_inverse"] == pytest.approx(0.45 + (0.10 if item["temperature_c"] == 28 else 0.0) + (0.25 if item["irradiance_category"] == "OI" else 0.15 if item["irradiance_category"] == "EI" else 0.0) - (0.03 if item["co2_ppm"] == 1000 else 0.0), abs=1e-8) for item in rates)


def test_growth_response_fit_has_ranked_parameters_and_holdout(tmp_path):
    _write_growth_fixture(tmp_path)
    rates = derive_tube_growth_rates(tmp_path)
    result = fit_ccmp1629_empirical_growth_response(rates)
    assert result["fit_status"] == "CONVERGED"
    assert result["identifiability"]["locally_full_column_rank"] is True
    assert result["split"]["calibration_n"] == 40
    assert result["split"]["holdout_n"] == 24
    assert result["holdout_metrics"]["rmse"] < 1e-6
    assert result["maturity_assignment"] == "NONE"


def test_quality_inspection_rejects_missing_required_manifest_dataset(tmp_path):
    _write_growth_fixture(tmp_path)
    with pytest.raises(ModelInputError, match="Required Series 4A source is absent"):
        inspect_series4a(tmp_path)



def _write_lc3_fixture(root: Path, *, omit_one_sample=False, negative_one_yield=False):
    dataset = root / "BCODMO-808174"
    dataset.mkdir(parents=True)
    path = dataset / "4a_photophys_raw.csv"
    fields = ["CO2", "Time", "Temp", "Phase", "Day", "Tube", "Irradiance", "fluor"]
    tube_light = {
        **{f"T{number}": "SOI" for number in (1, 2, 3)},
        **{f"T{number}": "OI" for number in (4, 5)},
        **{f"T{number}": "EI" for number in (6, 7, 8)},
    }
    skipped = False
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for co2 in (410, 1000):
            for temp in (20, 28, 36, 44):
                for phase, days in (("Acclimation", (3,)), ("Experiment", (1, 2, 3))):
                    for day in days:
                        for tube, irradiance in tube_light.items():
                            values = [100.0, 200.0]
                            time_points = [1.0, 800001.0]
                            for light_phase in range(7):
                                values.extend([120.0] * 6)
                                values.append(200.0)
                                time_points.extend([
                                    (light_phase * 60 + step * 10) * 1_000_000.0 + 1.0
                                    for step in range(1, 7)
                                ])
                                time_points.append((light_phase * 60 + 60.8) * 1_000_000.0 + 1.0)
                            if negative_one_yield and not skipped and co2 == 1000 and temp == 44 and phase == "Experiment" and day == 3 and tube == "T8":
                                values[7] = 220.0
                                skipped = True
                            for index, fluorescence in enumerate(values):
                                if omit_one_sample and not skipped and index == 20:
                                    skipped = True
                                    continue
                                writer.writerow({
                                    "CO2": co2, "Time": time_points[index], "Temp": temp,
                                    "Phase": phase, "Day": day, "Tube": tube,
                                    "Irradiance": irradiance, "fluor": fluorescence,
                                })
    return path


def test_lc3_processing_reconstructs_quantum_yields_and_preserves_negative_values(tmp_path):
    from gaiagenesis.research.bcodmo_series4a import derive_lc3_quantum_yields

    _write_lc3_fixture(tmp_path, negative_one_yield=True)
    rows, summary, group_response = derive_lc3_quantum_yields(tmp_path)
    assert len(rows) == 1792
    assert summary["curve_count"] == 256
    assert summary["treatment_light_group_count"] == 672
    assert len(group_response) == 672
    assert summary["negative_qy_light_records"] == 1
    assert rows[0]["qymax_fv_fm"] == pytest.approx(0.5)
    assert rows[0]["qy_light"] == pytest.approx(0.4)
    assert any(row["negative_qy_flag"] for row in rows)


def test_lc3_processing_rejects_incomplete_curve(tmp_path):
    from gaiagenesis.research.bcodmo_series4a import derive_lc3_quantum_yields

    _write_lc3_fixture(tmp_path, omit_one_sample=True)
    with pytest.raises(ModelInputError, match="Expected 51 LC3 samples"):
        derive_lc3_quantum_yields(tmp_path)
