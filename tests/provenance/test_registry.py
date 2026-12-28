import copy
import pytest
from gaiagenesis.core.errors import ScenarioValidationError
from gaiagenesis.provenance.registry import read_source_registry, validate_source_registry

def valid_record():
    return {"source_id":"PAPER-001","title":"Example technical source","creator":"Example Author","publisher":"Example Publisher",
      "source_type":"TECHNICAL_REPORT","publication_date":None,"retrieved_date":"2026-12-22","url":"https://example.org/report",
      "doi":None,"version":"1","license_status":"UNKNOWN","license_name":None,"checksum_sha256":None,
      "applicability_domain":"Software contract test only","limitations":["Synthetic test record; not a real source."],"notes":[]}

def test_empty_registry_is_valid_and_readable():
    assert read_source_registry("data/source_registry.json")=={"registry_version":"1.0","records":[]}
def test_valid_source_record():
    assert validate_source_registry({"registry_version":"1.0","records":[valid_record()]})["records"][0]["source_id"]=="PAPER-001"
def test_duplicate_source_ids_rejected():
    record=valid_record()
    with pytest.raises(ScenarioValidationError,match="Duplicate source_id"):
        validate_source_registry({"registry_version":"1.0","records":[record,copy.deepcopy(record)]})
def test_invalid_date_rejected():
    record=valid_record(); record["retrieved_date"]="not-a-date"
    with pytest.raises(ScenarioValidationError): validate_source_registry({"registry_version":"1.0","records":[record]})
def test_unknown_fields_rejected():
    record=valid_record(); record["impact_factor"]=99
    with pytest.raises(ScenarioValidationError): validate_source_registry({"registry_version":"1.0","records":[record]})
def test_packaged_and_repository_source_schemas_match():
    from pathlib import Path
    root=Path(__file__).resolve().parents[2]/"schemas/source-registry.schema.json"
    packaged=Path(__file__).resolve().parents[2]/"src/gaiagenesis/schemas/source-registry.schema.json"
    assert root.read_bytes()==packaged.read_bytes()
def test_scenario_external_evidence_requires_registered_source():
    from pathlib import Path
    import json
    from gaiagenesis.scenarios.validation import validate_scenario
    scenario=json.loads((Path(__file__).resolve().parents[2]/"configs/underwater/reference_scenario.json").read_text())
    scenario["boundary_conditions"][0]["evidence_class"]="LITERATURE_SUPPORTED"
    with pytest.raises(ScenarioValidationError,match="requires source_id"):
        validate_scenario(scenario,{"registry_version":"1.0","records":[valid_record()]})
def test_scenario_source_reference_must_exist_in_registry():
    from pathlib import Path
    import json
    from gaiagenesis.scenarios.validation import validate_scenario
    scenario=json.loads((Path(__file__).resolve().parents[2]/"configs/underwater/reference_scenario.json").read_text())
    scenario["boundary_conditions"][0]["source_id"]="MISSING-SOURCE"
    with pytest.raises(ScenarioValidationError,match="unknown source_id"):
        validate_scenario(scenario,{"registry_version":"1.0","records":[valid_record()]})
def test_scenario_accepts_registered_literature_reference():
    from pathlib import Path
    import json
    from gaiagenesis.scenarios.validation import validate_scenario
    scenario=json.loads((Path(__file__).resolve().parents[2]/"configs/underwater/reference_scenario.json").read_text())
    scenario["boundary_conditions"][0]["evidence_class"]="LITERATURE_SUPPORTED"
    scenario["boundary_conditions"][0]["source_id"]="PAPER-001"
    validate_scenario(scenario,{"registry_version":"1.0","records":[valid_record()]})
