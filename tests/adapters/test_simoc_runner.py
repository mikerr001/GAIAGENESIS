import importlib.util
from datetime import timedelta
from pathlib import Path
import pytest

RUNNER_PATH=Path(__file__).resolve().parents[2]/"adapters"/"simoc-abm"/"runner.py"
spec=importlib.util.spec_from_file_location("gaiagenesis_simoc_adapter",RUNNER_PATH)
module=importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)
execute_request=module.execute_request

class FakeModel:
    def __init__(self):
        self.step_num=0; self.elapsed_time=timedelta(); self.is_terminated=True
        self.termination_reason="time"; self.config=None
    def run(self,dT,max_steps): self.step_num=2; self.elapsed_time=timedelta(hours=2)
    def get_records(self,static=False): return {"step_num":[0,1,2],"agents":{},"static":{"fixture":True}}
class FakeFactory:
    @classmethod
    def from_config(cls,**config):
        model=FakeModel(); model.config=config; return model

def request(params=None):
    return {"contract_version":"1.0.0","run_id":"simoc-test","params":params or {"config":{"agents":{"fixture":{"amount":1}}}}}

def test_simoc_adapter_returns_contract_and_preserves_upstream_provenance():
    result=execute_request(request(),FakeFactory)
    assert result["run_id"]=="simoc-test"
    assert result["status"]=="success"
    assert result["result"]["engine"]=="SIMOC-ABM"
    assert result["provenance"]["upstream_status"]=="pending_admission"
    assert result["provenance"]["upstream_revision"]=="d77f44f1f76e78de3d4686c34497288f1eadaa6b"

def test_simoc_adapter_rejects_unmapped_or_incomplete_parameters():
    with pytest.raises(ValueError,match="params.config"): execute_request(request({"dT":1}),FakeFactory)
    with pytest.raises(ValueError,match="unsupported"): execute_request(request({"config":{"agents":{}},"hidden_state":{}}),FakeFactory)

def test_simoc_adapter_marks_max_steps_result_partial():
    class PartialModel(FakeModel):
        def run(self,dT,max_steps):
            self.step_num=max_steps; self.is_terminated=False; self.termination_reason=""
    class PartialFactory:
        @classmethod
        def from_config(cls,**config): return PartialModel()
    result=execute_request(request(),PartialFactory)
    assert result["status"]=="partial"
    assert result["diagnostics"][0]["code"]=="SIMOC_MAX_STEPS_REACHED"
