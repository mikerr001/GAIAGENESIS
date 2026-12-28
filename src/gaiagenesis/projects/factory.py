"""Project and starter-template factories."""
from datetime import datetime, timezone
from uuid import uuid4
from gaiagenesis.projects.catalogue import component_definition

def now_iso():
 return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

def add_component_to_project(project, category, name=None):
 revision=next(r for r in project["design_revisions"] if r["revision_id"]==project["current_design_revision"])
 definition=component_definition(category)
 component={"component_id":f"{category}-{uuid4().hex[:10]}","definition_id":definition["definition_id"],"definition_version":definition["version"],"name":name or category.replace("_"," ").title(),"category":definition["category"],"parameters":{},"geometry":definition["geometry"],"ports":definition["ports"]}
 revision["components"].append(component)
 project["updated_at"]=now_iso()
 return component

def new_project(name, project_id, template="blank", objective=""):
 env={"blank":"other","underwater":"underwater","kenya_asal":"semi_arid"}.get(template)
 if env is None: raise ValueError("template must be blank, underwater, or kenya_asal")
 system={"blank":"other","underwater":"underwater_enclosure","kenya_asal":"arid_terrestrial_enclosure"}[template]
 constraints={
 "blank":[],
 "underwater":["Hydrostatic pressure and depth are inputs; not solved in this preview.","Buoyancy, mooring and structural verification are outside current scope."],
 "kenya_asal":["Heat and thermal rejection require site measurements.","Dust loading, cleaning and maintenance intervals are design considerations.","Solar availability/storage are scenario inputs, not a global feasibility gate.","Water supply, quality and reuse constraints must be supplied."],
 }[template]
 now=now_iso()
 project={"schema_version":"1.0.0","project_id":project_id,"name":name,"description":"GAIAGENESIS engineering project. Structural validation is not physical validation.","created_at":now,"updated_at":now,"status":"draft","system_context":{"system_class":system,"deployment_environment":env,"design_objective":objective,"primary_constraints":constraints},"current_design_revision":"design-r0001","requirements":[],"design_revisions":[{"revision_id":"design-r0001","created_at":now,"label":"Initial design","change_summary":f"Created from {template} template.","components":[],"connections":[],"maturity":"concept"}],"scenarios":[{"scenario_id":f"scenario-{uuid4().hex[:10]}","name":{"blank":"Initial operating scenario","underwater":"Underwater deployment envelope","kenya_asal":"Kenya ASAL deployment envelope"}[template],"environment":env,"boundary_conditions":{},"time_basis":"user_defined"}],"studies":[],"datasets":[],"evidence":[]}
 if template!="blank":
  for category in ("enclosure","crop_unit","algal_unit","reservoir","pump"): add_component_to_project(project,category,f"Starter {category.replace('_',' ')}")
 return project
