"""Requirement and scenario authoring services."""
from uuid import uuid4
from gaiagenesis.projects.factory import now_iso
from gaiagenesis.projects.validation import validate_project

def add_requirement(project,statement,category="functional",priority="should",acceptance_criteria="",verification_method="not_defined"):
 if not isinstance(statement,str) or not statement.strip(): raise ValueError("Requirement statement cannot be empty")
 item={"requirement_id":"requirement-"+uuid4().hex[:10],"statement":statement.strip(),"category":category,"priority":priority,"status":"proposed","verification_method":verification_method,"acceptance_criteria":acceptance_criteria}
 project["requirements"].append(item);project["updated_at"]=now_iso()
 try:validate_project(project)
 except Exception:project["requirements"].pop();raise
 return item

def update_scenario(project,scenario_id,boundary_conditions,time_basis=None):
 scenario=next((s for s in project["scenarios"] if s["scenario_id"]==scenario_id),None)
 if scenario is None:raise ValueError("Unknown scenario")
 if not isinstance(boundary_conditions,dict):raise ValueError("boundary_conditions must be a JSON object")
 scenario["boundary_conditions"]=boundary_conditions
 if time_basis is not None:
  if not isinstance(time_basis,str) or not time_basis.strip():raise ValueError("time_basis must be a non-empty string")
  scenario["time_basis"]=time_basis
 project["updated_at"]=now_iso()
 validate_project(project)
 return scenario
