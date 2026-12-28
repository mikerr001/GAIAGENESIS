"""Engineering graph operations and first-order geometry."""
import math
from copy import deepcopy
from uuid import uuid4
from gaiagenesis.projects.factory import now_iso, add_component_to_project
from gaiagenesis.projects.catalogue import component_definition
from gaiagenesis.projects.validation import validate_project

def current_revision(project):
 return next(r for r in project["design_revisions"] if r["revision_id"]==project["current_design_revision"])

def add_component(project,category,name=None):
 component_definition(category)  # fail before changing the revision history
 revision=current_revision(project)
 if revision["components"] or revision["connections"]:
  create_design_revision(project,f"Add {category}","Auto-forked before editing the prior design snapshot.")
 item=add_component_to_project(project,category,name); validate_project(project); return item

def connect_components(project,source_component_id,source_port_id,target_component_id,target_port_id):
 revision=current_revision(project); components={c["component_id"]:c for c in revision["components"]}
 try:
  source=next(p for p in components[source_component_id]["ports"] if p["port_id"]==source_port_id)
  target=next(p for p in components[target_component_id]["ports"] if p["port_id"]==target_port_id)
 except (KeyError,StopIteration) as exc: raise ValueError("Selected component or port does not exist") from exc
 if source["direction"] not in ("out","bidirectional"): raise ValueError("Source port must be output or bidirectional")
 if target["direction"] not in ("in","bidirectional"): raise ValueError("Target port must be input or bidirectional")
 if (source["domain"],source["medium"])!=(target["domain"],target["medium"]): raise ValueError("Ports are incompatible: domain and medium must match")
 create_design_revision(project,"Connect components","Auto-forked before adding a typed connection.")
 revision=current_revision(project)
 connection={"connection_id":f"connection-{uuid4().hex[:10]}","source_component_id":source_component_id,"source_port_id":source_port_id,"target_component_id":target_component_id,"target_port_id":target_port_id,"domain":source["domain"],"medium":source["medium"],"status":"connected"}
 revision["connections"].append(connection)
 try: validate_project(project)
 except Exception: revision["connections"].pop(); raise
 project["updated_at"]=now_iso(); return connection

def update_component_geometry(project,component_id,geometry):
 component=next((c for c in current_revision(project)["components"] if c["component_id"]==component_id),None)
 if component is None: raise ValueError(f"Unknown component: {component_id}")
 shape=geometry.get("shape")
 required=("length_m","width_m","height_m") if shape in ("rectangular","box") else ("diameter_m","height_m") if shape=="cylindrical" else None
 if required is None: raise ValueError("Supported geometry: rectangular, cylindrical, box")
 values={}
 for key in required:
  value=geometry.get(key)
  if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<=0: raise ValueError(f"{key} must be finite and positive, in metres")
  values[key]=float(value)
 create_design_revision(project,f"Edit geometry: {component['name']}","Auto-forked before changing component dimensions.")
 component=next(c for c in current_revision(project)["components"] if c["component_id"]==component_id)
 component["geometry"]={"shape":shape,**values}; project["updated_at"]=now_iso(); validate_project(project); return component["geometry"]

def geometry_report(project):
 revision=current_revision(project); rows=[]
 for c in revision["components"]:
  g=c.get("geometry",{}); shape=g.get("shape"); volume=None; area=None
  if shape in ("rectangular","box"):
   length,width,height=g["length_m"],g["width_m"],g["height_m"]
   volume=length*width*height
   area=2*(length*width+length*height+width*height)
  elif shape=="cylindrical":
   diameter,height=g["diameter_m"],g["height_m"]; radius=diameter/2
   volume=math.pi*radius*radius*height
   area=2*math.pi*radius*(height+radius)
  rows.append({"component_id":c["component_id"],"name":c["name"],"category":c["category"],"shape":shape,"envelope_volume_m3":volume,"envelope_surface_area_m2":area,"geometry_status":"IMPLEMENTED" if volume is not None else "NOT_DEFINED"})
 return {"revision_id":revision["revision_id"],"component_count":len(rows),"connection_count":len(revision["connections"]),"components":rows,"total_component_envelope_volume_m3":sum(r["envelope_volume_m3"] or 0 for r in rows),"total_component_envelope_surface_area_m2":sum(r["envelope_surface_area_m2"] or 0 for r in rows),"interpretation":"GEOMETRIC_ENVELOPE_SUM_ONLY_NOT_USABLE_VOLUME_OR_PACKING_OR_STRUCTURAL_ANALYSIS"}

def create_design_revision(project,label,change_summary=""):
 previous=current_revision(project); new=deepcopy(previous); new["revision_id"]=f"design-{uuid4().hex[:10]}"; new["parent_revision_id"]=previous["revision_id"]; new["created_at"]=now_iso(); new["label"]=label; new["change_summary"]=change_summary
 project["design_revisions"].append(new); project["current_design_revision"]=new["revision_id"]; project["updated_at"]=new["created_at"]; validate_project(project); return new
