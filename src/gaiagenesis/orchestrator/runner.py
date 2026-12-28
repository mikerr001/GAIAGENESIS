"""Deterministic execution and provenance manifest generation."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime,timezone
import hashlib,json,platform,uuid
from gaiagenesis import __version__
from gaiagenesis.state.inventory import InventoryInput,calculate_inventory_balance
@dataclass(frozen=True)
class RunBundle:
    run: dict
    manifest: dict
def canonical_hash(value: object) -> str:
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")).hexdigest()
def execute_reference_run(scenario: dict,*,git_commit: str="UNKNOWN") -> RunBundle:
    inv=scenario.get("reference_inventory")
    if not isinstance(inv,dict): raise ValueError("Scenario must define reference_inventory for this first-slice runner.")
    result=calculate_inventory_balance(InventoryInput(**inv)).to_dict()
    run={"run_id":str(uuid.uuid4()),"scenario_id":scenario["scenario_id"],"scenario_version":scenario["scenario_version"],
      "execution_profile":scenario["execution_profile"],"status":"COMPLETED","model_id":"GENERIC_INVENTORY_BALANCE_V1",
      "outputs":{"inventory":result},"diagnostics":["Generic analytical reference component only.","No biological or physical validation is implied."],
      "limitations":["No biological kinetics, gas transfer, heat, optics, geometry or coupled processes are modelled."]}
    manifest={"manifest_version":"1.0","run_id":run["run_id"],"created_utc":datetime.now(timezone.utc).isoformat(),
      "git_commit":git_commit,"package_version":__version__,"python_version":platform.python_version(),
      "scenario_id":scenario["scenario_id"],"scenario_version":scenario["scenario_version"],
      "scenario_hash_sha256":canonical_hash(scenario),"input_hash_sha256":canonical_hash({"scenario":scenario,"reference_inventory":inv}),
      "execution_profile":scenario["execution_profile"],"method":"closed_form_inventory_balance","random_seed":None,
      "status":"COMPLETED","evidence_classes":sorted(set(scenario["evidence"].values())|{inv["evidence_class"]})}
    return RunBundle(run,manifest)
