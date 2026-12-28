"""Serialization and human-readable reporting for completed runs."""
from __future__ import annotations
import json
from pathlib import Path
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from gaiagenesis.orchestrator.runner import RunBundle
def write_run(bundle: "RunBundle",output_dir: str|Path) -> Path:
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    (out/"run.json").write_text(json.dumps(bundle.run,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    (out/"manifest.json").write_text(json.dumps(bundle.manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    inv=bundle.run["outputs"]["inventory"]
    fields=["inventory_id","initial_quantity","input_quantity","output_quantity","net_change","final_quantity","inventory_unit","evidence_class"]
    (out/"inventory.csv").write_text(",".join(fields)+"\n"+",".join(str(inv[k]) for k in fields)+"\n",encoding="utf-8")
    report=["GAIAGENESIS — REFERENCE RUN REPORT","",f"Run: {bundle.run['run_id']}",f"Scenario: {bundle.run['scenario_id']} v{bundle.run['scenario_version']}",
      f"Status: {bundle.run['status']}",f"Execution profile: {bundle.run['execution_profile']}","","GENERIC INVENTORY BALANCE",
      f"Inventory: {inv['inventory_id']}",f"Initial: {inv['initial_quantity']} {inv['inventory_unit']}",
      f"Input: {inv['input_quantity']:.12g} {inv['inventory_unit']}",f"Output: {inv['output_quantity']:.12g} {inv['inventory_unit']}",
      f"Final: {inv['final_quantity']:.12g} {inv['inventory_unit']}",f"Evidence: {inv['evidence_class']}","","LIMITATIONS",
      *[f"- {x}" for x in bundle.run["limitations"]]]
    (out/"report.txt").write_text("\n".join(report)+"\n",encoding="utf-8")
    return out
