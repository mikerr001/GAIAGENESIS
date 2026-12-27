import importlib.util
from pathlib import Path
import pytest
p=Path(__file__).resolve().parents[1]/"adapters/cnwgrass/runner.py"
s=importlib.util.spec_from_file_location("cnwgrass_test_runner",p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
def cfg():
 import json
 return json.loads((Path(__file__).resolve().parents[1]/"configs/cnwgrass/wheat_vegetative_reference.json").read_text())
class Frame:
 def __init__(self,rows,columns): self.rows=rows; self.columns=columns
 def to_dict(self,orient): assert orient=="records"; return self.rows
def fake(c):
 return {"axes":Frame([{"t":0,"nb_leaves":3},{"t":24,"nb_leaves":4}],["t","nb_leaves"]),
 "elements":Frame([{"t":24,"green_area":0.01,"An":0.2,"Rd":0.01,"Tr":0.03}],["t","green_area","An","Rd","Tr"]),
 "hiddenzones":Frame([{"t":24,"mstruct":0.1}],["t","mstruct"]),
 "organs":Frame([{"t":24,"organ":"roots","mstruct":0.2}],["t","organ","mstruct"]),
 "soils":Frame([{"t":24,"water_content":0.3,"nitrates":2.0}],["t","water_content","nitrates"])}
def test_cnwgrass_adapter_emits_native_crop_tables():
 r=m.execute_request({"contract_version":"1.0.0","run_id":"cnw-test","params":{"config":cfg()}},fake)
 assert r["result"]["engine"]=="CNW-Grass" and r["result"]["final_time_hours"]==24
 assert r["result"]["native_outputs"]["elements"]["final_rows"][0]["An"]==0.2
def test_cnwgrass_adapter_rejects_unselected_crop_profile():
 c=cfg(); c["scenario_id"]="underwater_lettuce"
 with pytest.raises(ValueError,match="Only the pinned ADEL-Wheat"): m.execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},fake)
def test_cnwgrass_adapter_requires_final_output_time():
 c=cfg(); c["stored_times"]=[23]
 with pytest.raises(ValueError,match="ending at simulation_stop_hour_exclusive"): m.execute_request({"contract_version":"1.0.0","run_id":"bad","params":{"config":c}},fake)
