import importlib.util
from pathlib import Path
import pytest
p=Path(__file__).resolve().parents[1]/"adapters/pbr06/runner.py"
s=importlib.util.spec_from_file_location("pbr06_test_runner",p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
def cfg():
 import json
 return json.loads((Path(__file__).resolve().parents[1]/"configs/pbrbiosphere/pbr06_synthetic.json").read_text())
class Frame:
 def to_dict(self,orient): return [{"time_days":0.0,"oxygen_mmol":1000.0,"carbon_dioxide_mmol":500.0,"water_l":100.0,"nitrogen_mmol":100.0,"phosphorus_mmol":10.0},{"time_days":1.0,"oxygen_mmol":999.8,"carbon_dioxide_mmol":500.2,"water_l":100.0,"nitrogen_mmol":100.0,"phosphorus_mmol":10.0}]
def test_pbr06_maps_habitat_inventory_to_canonical_state():
 r=m.execute_request({"contract_version":"1.0.0","run_id":"pbr06-test","params":{"config":cfg()}},lambda c:Frame())
 pools={p["pool_id"]:p for p in r["result"]["canonical_state"]["pools"]}
 assert pools["HABITAT_CO2_C"]["resource_id"]=="C" and pools["HABITAT_CO2_O"]["resource_id"]=="O"
def test_pbr06_requires_explicit_inventory_rates():
 c=cfg(); del c["inputs"]["o2_algae_net_mmol_day"]
 with pytest.raises(ValueError,match="inputs has invalid fields"): m.execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},lambda c:Frame())
def test_pbr06_rejects_negative_initial_stock():
 c=cfg(); c["initial"]["oxygen_mmol"]=-1
 with pytest.raises(ValueError,match="initial inventories"): m.execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},lambda c:Frame())
