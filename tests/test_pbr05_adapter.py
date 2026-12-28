import importlib.util
from pathlib import Path
import pytest
p=Path(__file__).resolve().parents[1]/"adapters/pbr05/runner.py"
s=importlib.util.spec_from_file_location("pbr05_test_runner",p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
def cfg():
 import json
 return json.loads((Path(__file__).resolve().parents[1]/"configs/pbrbiosphere/pbr05_synthetic.json").read_text())
def decision(c): return {"mode":"NORMAL","actions":{"light_fraction":1.0,"gas_flow_fraction":0.0,"cooling_fraction":0.0},"reasons":["within configured bands"],"requires_operator_confirmation":True,"automatic_actuation_permitted":False}
def test_pbr05_never_issues_actuator_commands():
 r=m.execute_request({"contract_version":"1.0.0","run_id":"pbr05-test","params":{"config":cfg()}},decision)
 assert r["result"]["actuator_commands_issued"] is False and r["result"]["decision"]["automatic_actuation_permitted"] is False
def test_pbr05_rejects_automatic_actuation_permission():
 def bad(c): return {"automatic_actuation_permitted":True}
 with pytest.raises(ValueError,match="rejects any automatic actuation"): m.execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":cfg()}},bad)
def test_pbr05_requires_explicit_sensor_quality_fields():
 c=cfg(); del c["snapshot"]["valid"]
 with pytest.raises(ValueError,match="snapshot must contain"): m.execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},decision)
