"""Deterministic engineering design inspection and immutable run receipts."""
import hashlib,json,math
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4
from gaiagenesis.projects.design import geometry_report
from gaiagenesis.projects.validation import validate_project
from gaiagenesis.coupling.balance import run_coupled_balance

def canonical_hash(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def preflight(project,scenario_id=None):
 validate_project(project); revision=next(r for r in project["design_revisions"] if r["revision_id"]==project["current_design_revision"])
 scenario=next((s for s in project["scenarios"] if scenario_id is None or s["scenario_id"]==scenario_id),None)
 blockers=[]; warnings=["This preview computes geometry and engineering graph integrity only.","No biological growth, gas exchange kinetics, crop yield, thermal dynamics, CFD, FEA or life-support performance is simulated."]
 if scenario is None: blockers.append("No matching scenario exists.")
 if not revision["components"]: warnings.append("The current design contains no components.")
 for component in revision["components"]:
  geometry=component.get("geometry",{});shape=geometry.get("shape")
  if not geometry:warnings.append(f"Component {component['component_id']} has no geometry.");continue
  required=("length_m","width_m","height_m") if shape in ("rectangular","box") else ("diameter_m","height_m") if shape=="cylindrical" else None
  if required is None:blockers.append(f"Component {component['component_id']} uses unsupported geometry shape {shape!r}.");continue
  for key in required:
   value=geometry.get(key)
   if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<=0:blockers.append(f"Component {component['component_id']} requires a finite positive {key} in metres.")
 return {"ready":not blockers,"blockers":blockers,"warnings":warnings,"design_revision_id":revision["revision_id"],"scenario_id":scenario["scenario_id"] if scenario else None,"design_hash":canonical_hash(revision),"scenario_hash":canonical_hash(scenario) if scenario else None}

def execute_design_study(project,output_root,scenario_id=None,coupled_balance_input=None):
 check=preflight(project,scenario_id)
 if not check["ready"]: raise ValueError("Study preflight blocked: "+"; ".join(check["blockers"]))
 design_snapshot=next(r for r in project["design_revisions"] if r["revision_id"]==check["design_revision_id"])
 scenario_snapshot=next(s for s in project["scenarios"] if s["scenario_id"]==check["scenario_id"])
 receipt={"run_id":"run-"+uuid4().hex[:12],"created_at":datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00","Z"),"project_id":project["project_id"],"design_revision_id":check["design_revision_id"],"scenario_id":check["scenario_id"],"design_hash":check["design_hash"],"scenario_hash":check["scenario_hash"],"design_snapshot":deepcopy(design_snapshot),"scenario_snapshot":deepcopy(scenario_snapshot),"software_version":"0.4.0.dev0","study_type":"engineering_geometry_and_graph_inspection","maturity":"IMPLEMENTED","preflight":check,"results":geometry_report(project),"limitations":["Component envelope volume is not internal usable volume.","Summed component volumes are not system free volume or packing.","Connections represent typed topology, not solved flow or pressure.","This is not a calibrated or validated engineering model."]}
 if coupled_balance_input is not None:
  balance_result=run_coupled_balance(coupled_balance_input).to_dict()
  receipt["resource_accounting"]={"input_hash":canonical_hash(coupled_balance_input),"input":deepcopy(coupled_balance_input),"result":balance_result,"maturity":"IMPLEMENTED","interpretation":"ELEMENTAL_INVENTORY_TRANSFER_ACCOUNTING_ONLY_NOT_BIOLOGICAL_KINETICS"}
  receipt["study_type"]="engineering_geometry_graph_and_resource_accounting"
  receipt["limitations"].append("Resource ledger applies user-specified constant fluxes; it does not calculate biological rates, growth, photosynthesis, nutrient uptake or gas-transfer kinetics.")
 receipt["receipt_sha256"]=canonical_hash(receipt)
 directory=Path(output_root)/project["project_id"]/"runs"; directory.mkdir(parents=True,exist_ok=True); path=directory/(receipt["run_id"]+".json"); path.write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 return {"receipt":receipt,"path":str(path)}
