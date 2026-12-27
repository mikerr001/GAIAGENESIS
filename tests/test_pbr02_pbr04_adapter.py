import importlib.util
from pathlib import Path
import pytest
RUNNER=Path(__file__).resolve().parents[1]/"adapters"/"pbr02-pbr04"/"runner.py"
spec=importlib.util.spec_from_file_location("gaiagenesis_pbr0204_adapter",RUNNER)
module=importlib.util.module_from_spec(spec); assert spec.loader is not None; spec.loader.exec_module(module)
execute_request=module.execute_request
def config():
    import json
    return json.loads((Path(__file__).resolve().parents[1]/"configs/pbrbiosphere/pbr02_pbr04_synthetic.json").read_text())
class FakeFrame:
    def to_dict(self,orient):
        assert orient=="records"
        return [{"time_days":0.0,"biomass_gDW_L":0.1,"dic_mmolC_L":2.0,"dissolved_oxygen_mmol_L":0.2,"nitrogen_mmol_L":1.0,"phosphorus_mmol_L":0.1,"temperature_C":25.0,"geometry_volume_closure_relative_error":0.0,
          "path_average_PAR_umol_m2_s":100.0,"o2_liquid_to_gas_mmol_day":0.0,"headspace_oxygen_mmol":0.1},
         {"time_days":0.5,"biomass_gDW_L":0.11,"dic_mmolC_L":1.99,"dissolved_oxygen_mmol_L":0.21,"nitrogen_mmol_L":0.99,"phosphorus_mmol_L":0.099,"temperature_C":25.1,"geometry_volume_closure_relative_error":0.0,
          "path_average_PAR_umol_m2_s":90.0,"o2_liquid_to_gas_mmol_day":0.01,"headspace_oxygen_mmol":0.11}]
def request(): return {"contract_version":"1.0.0","run_id":"pbr0204-test","params":{"config":config()}}
def test_pbr0204_adapter_envelope_and_explicit_disabled_carbon_transfer():
    result=execute_request(request(),lambda c:FakeFrame())
    assert result["status"]=="success" and result["run_id"]=="pbr0204-test"
    assert result["result"]["coupling"]["oxygen_liquid_headspace_transfer"]=="ENABLED"
    assert result["result"]["coupling"]["carbon_gas_transfer"]=="DISABLED_PENDING_CARBONATE_SPECIATION"
    assert result["provenance"]["upstream_status"]=="pending_admission"
    pools={p["pool_id"]:p for p in result["result"]["canonical_state"]["pools"]}
    assert pools["HEADSPACE_O2_O"]["resource_id"]=="O"
def test_pbr0204_adapter_rejects_geometry_field_omission():
    c=config(); del c["geometry"]["headspace_volume_l"]
    with pytest.raises(ValueError,match="geometry must contain exactly"):
        execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},lambda c:FakeFrame())
def test_pbr0204_adapter_rejects_invalid_photoperiod():
    c=config(); c["environment"]["photoperiod_hours"]=30
    with pytest.raises(ValueError,match="light schedule"):
        execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},lambda c:FakeFrame())
