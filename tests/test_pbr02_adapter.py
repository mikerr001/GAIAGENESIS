import importlib.util
from pathlib import Path
import pytest
RUNNER=Path(__file__).resolve().parents[1]/"adapters"/"pbr02"/"runner.py"
spec=importlib.util.spec_from_file_location("gaiagenesis_pbr02_adapter",RUNNER)
module=importlib.util.module_from_spec(spec); assert spec.loader is not None; spec.loader.exec_module(module)
execute_request=module.execute_request
def config():
    import json
    return json.loads((Path(__file__).resolve().parents[1]/"configs/pbrbiosphere/pbr02_synthetic.json").read_text())
class FakeFrame:
    def to_dict(self,orient):
        assert orient=="records"
        return [{"time_days":0.0,"biomass_gDW_L":0.1,"dic_mmolC_L":2.0,"oxygen_mmol_L":0.2,"nitrogen_mmol_L":1.0,"phosphorus_mmol_L":0.1},
                {"time_days":0.5,"biomass_gDW_L":0.11,"dic_mmolC_L":1.99,"oxygen_mmol_L":0.21,"nitrogen_mmol_L":0.99,"phosphorus_mmol_L":0.099}]
def request():
    return {"contract_version":"1.0.0","run_id":"pbr02-test","params":{"config":config()}}
def test_pbr02_adapter_envelope_and_source_provenance():
    result=execute_request(request(),lambda cfg:FakeFrame())
    assert result["status"]=="success" and result["run_id"]=="pbr02-test"
    assert result["result"]["engine"]=="PBR-02" and result["result"]["row_count"]==2
    assert result["provenance"]["source_revision"]=="465946b5557d85f452b0ee6b60eca6a35c85562d"
    assert result["provenance"]["evidence_status"]=="NOT_ASSESSED"
    pools={p["pool_id"]:p for p in result["result"]["canonical_state"]["pools"]}
    assert pools["CULTURE_WATER"]["quantity"]==pytest.approx(0.997)
    assert pools["DISSOLVED_O2_O"]["resource_id"]=="O"
def test_pbr02_adapter_rejects_missing_parameter_fields():
    cfg=config(); del cfg["parameters"]["q_c"]
    with pytest.raises(ValueError,match="parameters must contain exactly"):
        execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":cfg}},lambda cfg:FakeFrame())
def test_pbr02_adapter_rejects_nonpositive_solver_tolerance():
    cfg=config(); cfg["solver"]["rtol"]=0
    with pytest.raises(ValueError,match="solver tolerances"):
        execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":cfg}},lambda cfg:FakeFrame())
