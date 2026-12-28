import importlib.util
from pathlib import Path
import pytest
p=Path(__file__).resolve().parents[1]/"adapters/pbr03/runner.py"
s=importlib.util.spec_from_file_location("pbr03_test_runner",p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
def cfg():
 import json
 return json.loads((Path(__file__).resolve().parents[1]/"configs/pbrbiosphere/pbr03_synthetic.json").read_text())
class Frame:
 def to_dict(self,orient): return [{"time_hours":0.0,"phase_hours":6.0,"morning_output_proxy":0.5},{"time_hours":72.0,"phase_hours":6.0,"morning_output_proxy":0.5}]
def test_pbr03_adapter_is_organism_scoped_and_returns_phase_series():
 r=m.execute_request({"contract_version":"1.0.0","run_id":"pbr03-test","params":{"config":cfg()}},lambda c:Frame())
 assert r["result"]["organism_id"]=="Synechococcus elongatus PCC 7942" and r["result"]["row_count"]==2
def test_pbr03_rejects_other_organisms():
 c=cfg(); c["organism_id"]="Phaeodactylum tricornutum"
 with pytest.raises(ValueError,match="scoped only"): m.execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},lambda c:Frame())
def test_pbr03_requires_explicit_prc_bins():
 c=cfg(); c["parameters"]["light_prc_hours"]=[0,0]
 with pytest.raises(ValueError,match="PRCs must each match"): m.execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},lambda c:Frame())
