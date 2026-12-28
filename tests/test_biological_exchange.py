from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.coupling.biological_exchange import run_biological_exchange


ROOT = Path(__file__).resolve().parents[1]


def _input():
    source = json.loads((ROOT / "configs/coupled/algae_crop_synthetic.json").read_text())
    return {
        "model_id": "SYNTHETIC-ALGAE-CROP-EXCHANGE",
        "duration": source["duration"],
        "time_unit": source["time_unit"],
        "state": source["state"],
        "processes": [
            {
                "process_id": "algae-carbon-fixation",
                "organism_id": "algae-compartment-1",
                "taxon": "Synechococcus elongatus PCC 7942",
                "process_type": "algae_photosynthesis",
                "evidence_class": "SYNTHETIC",
                "model_id": "PBR-02",
                "model_revision": "fixture-only",
                "fluxes": [
                    {
                        "flux_id": "dic-to-algae",
                        "resource_id": "C",
                        "source_pool": "DIC_C",
                        "destination_pool": "ALGAE_C",
                        "rate": 0.1,
                        "rate_unit": "kg/day",
                    }
                ],
            },
            {
                "process_id": "algae-biomass-transfer",
                "organism_id": "crop-compartment-1",
                "taxon": "Lactuca sativa",
                "process_type": "biomass_transfer",
                "evidence_class": "SYNTHETIC",
                "fluxes": [
                    {
                        "flux_id": "algae-to-crop-carbon",
                        "resource_id": "C",
                        "source_pool": "ALGAE_C",
                        "destination_pool": "CROP_C",
                        "rate": 0.01,
                        "rate_unit": "kg/day",
                    }
                ],
            },
        ],
    }


def test_biological_exchange_records_organism_process_and_balances_elements():
    result = run_biological_exchange(_input())
    assert result["conservation_passed"] is True
    assert result["processes"][0]["taxon"] == "Synechococcus elongatus PCC 7942"
    assert result["processes"][1]["taxon"] == "Lactuca sativa"
    assert result["result"]["resource_balances"]["C"]["residual_kg"] == pytest.approx(0.0)
    assert result["execution_profile"] == "ACCOUNTING_ONLY"
    assert result["evidence_status"] == "NOT_ASSESSED"


def test_biological_exchange_does_not_infer_rates_or_default_stoichiometry():
    data = _input()
    del data["processes"][0]["fluxes"][0]["rate"]
    with pytest.raises(ModelInputError, match="either rate/rate_unit or rate_samples"):
        run_biological_exchange(data)


def test_biological_exchange_rejects_duplicate_process_and_flux_ids():
    data = _input()
    data["processes"].append(deepcopy(data["processes"][0]))
    with pytest.raises(ModelInputError, match="unique"):
        run_biological_exchange(data)
    data = _input()
    data["processes"][1]["fluxes"][0]["flux_id"] = "dic-to-algae"
    with pytest.raises(ModelInputError, match="globally unique"):
        run_biological_exchange(data)


def test_measured_process_requires_source_id():
    data = _input()
    data["processes"][0]["evidence_class"] = "MEASURED_PROJECT"
    with pytest.raises(ModelInputError, match="requires source_id"):
        run_biological_exchange(data)


def test_biological_exchange_integrates_time_varying_model_fluxes_without_extrapolation():
    data = _input()
    data["processes"][0]["fluxes"][0] = {
        "flux_id": "dic-to-algae-sampled",
        "resource_id": "C",
        "source_pool": "DIC_C",
        "destination_pool": "ALGAE_C",
        "rate_samples": [
            {"time_s": 0, "rate": 0.1, "rate_unit": "kg/day"},
            {"time_s": 43200, "rate": 0.2, "rate_unit": "kg/day"},
            {"time_s": 86400, "rate": 0.2, "rate_unit": "kg/day"},
        ],
    }
    result = run_biological_exchange(data)
    integration = result["processes"][0]["flux_integrations"][0]["integration"]
    assert integration["integrated_mass_kg"] == pytest.approx(0.15)
    pools = {item["pool_id"]: item for item in result["result"]["final_state"]["pools"]}
    assert pools["DIC_C"]["quantity"] == pytest.approx(0.85)
    # The existing 0.01 kg/day algae-to-crop transfer also depletes ALGAE_C.
    assert pools["ALGAE_C"]["quantity"] == pytest.approx(0.64)


def test_biological_exchange_rejects_flux_series_that_do_not_cover_study_window():
    data = _input()
    data["processes"][0]["fluxes"][0] = {
        "flux_id": "dic-to-algae-sampled",
        "resource_id": "C",
        "source_pool": "DIC_C",
        "destination_pool": "ALGAE_C",
        "rate_samples": [
            {"time_s": 10, "rate": 0.1, "rate_unit": "kg/day"},
            {"time_s": 86400, "rate": 0.2, "rate_unit": "kg/day"},
        ],
    }
    with pytest.raises(ModelInputError, match="begin exactly"):
        run_biological_exchange(data)
