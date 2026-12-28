"""Loopback-only browser application for the GAIAGENESIS engineering preview."""
from __future__ import annotations
import json
import mimetypes
from importlib.resources import files
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, unquote, parse_qs
from gaiagenesis.projects.catalogue import component_categories
from gaiagenesis.projects.design import add_component, connect_components, update_component_geometry, geometry_report, create_design_revision, current_revision
from gaiagenesis.projects.factory import new_project
from gaiagenesis.projects.store import ProjectStore
from gaiagenesis.projects.studies import preflight, execute_design_study
from gaiagenesis.projects.requirements import add_requirement, update_scenario
from gaiagenesis.models.registry import list_models
from gaiagenesis.projects.cad_artifacts import persist_cad_artifacts
from gaiagenesis.projects.cad_sketches import solve_sketch
from gaiagenesis.projects.cad_assemblies import validate_assembly

HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GAIAGENESIS Engineering Preview</title>
<style>
:root{color-scheme:dark;--bg:#0b1118;--panel:#121c27;--line:#263747;--muted:#9aabba;--text:#e8f0f5;--accent:#77d4b0}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,Segoe UI,sans-serif}header{padding:18px 24px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:18px;flex-wrap:wrap}.cad-link{margin-left:auto;color:var(--accent);text-decoration:none;border:1px solid var(--line);padding:7px 10px;border-radius:7px;font-size:12px;letter-spacing:.08em}h1{font-size:19px;margin:0}h2{font-size:17px;margin:0 0 12px}small,.muted{color:var(--muted)}main{max-width:1400px;margin:auto;padding:18px;display:grid;grid-template-columns:280px 1fr;gap:16px}.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:15px;margin-bottom:14px}label{display:block;color:var(--muted);font-size:13px}input,select,button{font:inherit;color:var(--text);background:#0d1721;border:1px solid #33495b;border-radius:7px;padding:9px;margin:4px 0 9px;width:100%}button{cursor:pointer;background:#18372f;border-color:#2b6a58}button.secondary{background:#172330;border-color:#33495b}.tabs,.row{display:flex;gap:8px;flex-wrap:wrap}.tabs button,.row>*{flex:1}.active{outline:1px solid var(--accent)}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px}.item,.metric{border:1px solid var(--line);border-radius:8px;padding:11px;background:#0d1721}.metric strong{font-size:22px;display:block}table{width:100%;border-collapse:collapse;font-size:13px}td,th{padding:8px;border-bottom:1px solid var(--line);text-align:left}pre{white-space:pre-wrap;word-break:break-word;background:#08111a;padding:12px;border-radius:8px;max-height:420px;overflow:auto}.status{color:var(--accent)}@media(max-width:780px){main{grid-template-columns:1fr;padding:10px}}
</style></head><body><header><h1>GAIAGENESIS</h1><small>ENGINEERING & ANALYSIS PREVIEW · LOCAL WORKSPACE</small><a class="cad-link" href="/cad/">CAD WORKBENCH</a></header>
<main><aside><section class="panel"><h2>Projects</h2><div id="projects"></div><label>Import project JSON</label><input id="importfile" type="file" accept="application/json"><button class="secondary" onclick="importProject()">Import project</button></section><section class="panel"><h2>New project</h2>
<label>Name</label><input id="name" value="Underwater Agriculture Concept"><label>Project ID</label><input id="pid" value="underwater-concept"><label>Template</label><select id="template"><option value="underwater">Underwater agriculture</option><option value="kenya_asal">Kenya ASAL enclosure</option><option value="blank">Blank enclosed system</option></select><label>Objective</label><input id="objective" placeholder="Design objective"><button onclick="createProject()">Create project</button></section></aside>
<section id="work"><section class="panel"><h2>Welcome</h2><p class="muted">Create or open a project to define its physical system, inspect geometry and execute the supported engineering study.</p></section></section></main>
<script>
var active=null,project=null,tab="overview";
function el(id){return document.getElementById(id)}
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function api(path,method,body){return fetch(path,{method:method||"GET",headers:{"Content-Type":"application/json"},body:body?JSON.stringify(body):null}).then(function(r){return r.json().then(function(d){if(!r.ok)throw Error(d.error||r.statusText);return d})})}
function refresh(){api("/api/projects").then(function(d){el("projects").innerHTML=d.projects.map(function(p){return '<button class="secondary" onclick="openProject(&quot;'+p.project_id+'&quot;)">'+esc(p.name)+'<br><small>'+esc(p.project_id)+'</small></button>'}).join("")||'<small>No projects yet</small>'})}
function createProject(){api("/api/projects","POST",{name:el("name").value,project_id:el("pid").value,template:el("template").value,objective:el("objective").value}).then(function(d){openProject(d.project.project_id)}).catch(alert)}
function openProject(id){api("/api/projects/"+id).then(function(d){active=id;project=d.project;tab="overview";refresh();render()}).catch(alert)}
function downloadProject(){fetch("/api/projects/"+active+"/export").then(function(r){if(!r.ok)throw Error("Export failed");return r.blob()}).then(function(blob){var a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=active+".gaiagenesis.json";a.click();URL.revokeObjectURL(a.href)}).catch(alert)}
function importProject(){var f=el("importfile").files[0];if(!f)return alert("Choose a project JSON file first");var reader=new FileReader();reader.onload=function(){try{var data=JSON.parse(reader.result);api("/api/import","POST",data).then(function(d){openProject(d.project.project_id)}).catch(alert)}catch(e){alert("Invalid JSON: "+e.message)}};reader.readAsText(f)}
function revision(){return project.design_revisions.find(function(r){return r.revision_id===project.current_design_revision})}
function setTab(t){tab=t;render()}
function nav(){return '<div class="tabs">'+["overview","design","study","models","runs"].map(function(t){return '<button class="'+(tab===t?"active":"secondary")+'" onclick="setTab(&quot;'+t+'&quot;)">'+t.toUpperCase()+'</button>'}).join("")+'</div>'}
function render(){if(!project)return;el("work").innerHTML=nav()+(tab==="overview"?overview():tab==="design"?design():tab==="study"?study():tab==="models"?models():runs());if(tab==="design")bindPorts();if(tab==="study"){loadScenarioBoundary();loadStudyModels();}if(tab==="models")loadModels();if(tab==="runs")loadRuns()}
function models(){return '<section class="panel"><h2>Model registry</h2><p class="muted">Available model adapters, their scenario scope, execution maturity and evidence boundaries. A listed model is not automatically calibrated or validated.</p><div id="model-list">Loading model registry…</div></section>'}
function loadModels(){api("/api/models").then(function(d){el("model-list").innerHTML=d.models.map(function(m){return '<div class="item"><b>'+esc(m.display_name)+'</b> <span class="status">'+esc(m.maturity)+' · '+esc(m.execution_profile)+'</span><br><small>'+esc(m.engine)+' · '+esc(m.native_time_basis)+'</small><p>'+esc(m.scenario_domains.join(", "))+'</p><p>Capabilities: '+esc(m.capabilities.join(", "))+'</p><p>Canonical mapping: '+esc(m.canonical_mapping)+'</p><ul>'+m.limitations.map(function(x){return '<li>'+esc(x)+'</li>'}).join("")+'</ul><small>'+esc(m.source_repository||"GAIAGENESIS core")+' · '+esc(m.source_revision||"")+'</small></div>'}).join("")}).catch(function(e){el("model-list").textContent=e.message})}
function overview(){var r=revision();return '<section class="panel"><div class="row"><h2>'+esc(project.name)+'</h2><button onclick="downloadProject()">Export project JSON</button></div><p>'+esc(project.system_context.design_objective||project.description)+'</p><div class="grid"><div class="metric"><strong>'+r.components.length+'</strong><small>Components</small></div><div class="metric"><strong>'+r.connections.length+'</strong><small>Connections</small></div><div class="metric"><strong>'+project.design_revisions.length+'</strong><small>Design revisions</small></div><div class="metric"><strong>'+project.scenarios.length+'</strong><small>Scenarios</small></div></div><p class="muted">Environment: '+esc(project.system_context.deployment_environment)+' · Revision: '+esc(r.revision_id)+'</p></section><section class="panel"><h2>Requirements</h2>'+project.requirements.map(function(q){return '<div class="item"><b>'+esc(q.priority)+'</b> · '+esc(q.category)+'<p>'+esc(q.statement)+'</p><small>'+esc(q.status)+' · '+esc(q.verification_method||"not_defined")+'</small></div>'}).join("")+'<label>New requirement</label><input id="reqtext" placeholder="The system shall…"><div class="row"><select id="reqcat"><option>functional</option><option>performance</option><option>environmental</option><option>safety</option><option>operability</option><option>maintainability</option><option>scientific</option><option>other</option></select><select id="reqpriority"><option>must</option><option selected>should</option><option>could</option><option>deferred</option></select><button onclick="addRequirement()">Add requirement</button></div></section><section class="panel"><h2>Constraints</h2>'+(project.system_context.primary_constraints||[]).map(function(x){return '<p>• '+esc(x)+'</p>'}).join("")+'</section>'}
function addRequirement(){api("/api/projects/"+active+"/requirements","POST",{statement:el("reqtext").value,category:el("reqcat").value,priority:el("reqpriority").value}).then(function(){openProject(active)}).catch(alert)}
function design(){var r=revision();var cats=["enclosure","crop_unit","algal_unit","reservoir","pump","gas_exchange","energy","sensor","controller"];return '<section class="panel"><h2>Engineering design</h2><div class="row"><input id="revision-label" value="Design variant"><button onclick="newRevision()">Create revision snapshot</button></div><p class="muted">Add components, define dimensions in metres and connect compatible ports. Geometry is first-order envelope calculation, not a CAD/FEA solver.</p><div class="row"><select id="category">'+cats.map(function(c){return '<option>'+c+'</option>'}).join("")+'</select><input id="cname" placeholder="Component name (optional)"><button onclick="addComponent()">Add component</button></div><div class="grid">'+r.components.map(function(c){return '<div class="item"><b>'+esc(c.name)+'</b><br><small>'+esc(c.component_id)+'</small><label>Geometry JSON (m)</label><input id="geom-'+c.component_id+'" value="'+esc(JSON.stringify(c.geometry||{}))+'"><button class="secondary" onclick="saveGeometry(&quot;'+c.component_id+'&quot;)">Save geometry</button><details><summary>Ports</summary>'+c.ports.map(function(p){return '<small>'+esc(p.port_id)+' · '+esc(p.direction)+' · '+esc(p.domain)+' / '+esc(p.medium)+'</small><br>'}).join("")+'</details></div>'}).join("")+'</div></section><section class="panel"><h2>System topology</h2>'+topology()+'</section><section class="panel"><h2>Connect components</h2><div class="row"><div><label>Source</label><select id="src" onchange="bindPorts()">'+r.components.map(function(c){return '<option value="'+c.component_id+'">'+esc(c.name)+'</option>'}).join("")+'</select><select id="srcport"></select></div><div><label>Destination</label><select id="dst" onchange="bindPorts()">'+r.components.map(function(c){return '<option value="'+c.component_id+'">'+esc(c.name)+'</option>'}).join("")+'</select><select id="dstport"></select></div><button onclick="connect()">Connect</button></div><table><tr><th>Source</th><th>Destination</th><th>Medium</th></tr>'+r.connections.map(function(c){return '<tr><td>'+esc(c.source_component_id)+':'+esc(c.source_port_id)+'</td><td>'+esc(c.target_component_id)+':'+esc(c.target_port_id)+'</td><td>'+esc(c.medium)+'</td></tr>'}).join("")+'</table></section><section class="panel"><h2>Geometry report</h2><button onclick="geometry()">Calculate geometry</button><pre id="geomreport">No report generated.</pre></section>'}
function topology(){var r=revision(),pos={},h=Math.max(150,Math.ceil(r.components.length/3)*145),svg='<svg viewBox="0 0 900 '+h+'" width="100%" role="img" aria-label="Typed system topology">';r.components.forEach(function(c,i){pos[c.component_id]={x:25+(i%3)*290,y:20+Math.floor(i/3)*145}});r.connections.forEach(function(c){var a=pos[c.source_component_id],b=pos[c.target_component_id];if(a&&b)svg+='<line x1="'+(a.x+185)+'" y1="'+(a.y+40)+'" x2="'+b.x+'" y2="'+(b.y+40)+'" stroke="#77d4b0" stroke-width="2"/>'});r.components.forEach(function(c){var p=pos[c.component_id];svg+='<rect x="'+p.x+'" y="'+p.y+'" width="185" height="80" rx="8" fill="#172b36" stroke="#77d4b0"/><text x="'+(p.x+10)+'" y="'+(p.y+30)+'" fill="#e8f0f5" font-size="13">'+esc(c.name).slice(0,22)+'</text><text x="'+(p.x+10)+'" y="'+(p.y+53)+'" fill="#9aabba" font-size="10">'+esc(c.category)+'</text>'});svg+='</svg>';return r.components.length?svg:'<p class="muted">Add components to populate the system topology.</p>'}
function bindPorts(){if(!el("src"))return;var r=revision();function fill(componentId,target){var c=r.components.find(function(x){return x.component_id===componentId});el(target).innerHTML=(c?c.ports:[]).map(function(p){return '<option value="'+p.port_id+'">'+esc(p.name)+' ('+p.direction+'; '+p.medium+')</option>'}).join("")}fill(el("src").value,"srcport");fill(el("dst").value,"dstport")}
function newRevision(){api("/api/projects/"+active+"/revisions","POST",{label:el("revision-label").value,change_summary:"User-created design variant"}).then(function(){openProject(active)}).catch(alert)}
function addComponent(){api("/api/projects/"+active+"/components","POST",{category:el("category").value,name:el("cname").value}).then(function(){openProject(active)}).catch(alert)}
function saveGeometry(id){var g;try{g=JSON.parse(el("geom-"+id).value)}catch(e){return alert("Geometry must be valid JSON")}api("/api/projects/"+active+"/components/"+id+"/geometry","PUT",g).then(function(){openProject(active)}).catch(alert)}
function connect(){api("/api/projects/"+active+"/connections","POST",{source_component_id:el("src").value,source_port_id:el("srcport").value,target_component_id:el("dst").value,target_port_id:el("dstport").value}).then(function(){openProject(active)}).catch(alert)}
function geometry(){api("/api/projects/"+active+"/geometry").then(function(d){el("geomreport").textContent=JSON.stringify(d,null,2)}).catch(alert)}
function study(){return '<section class="panel"><h2>Scenario and study configuration</h2><label>Scenario</label><select id="scenario" onchange="loadScenarioBoundary()">'+project.scenarios.map(function(s){return '<option value="'+s.scenario_id+'">'+esc(s.name)+'</option>'}).join("")+'</select><label>Boundary conditions JSON (values require explicit units and evidence class)</label><textarea id="boundary" rows="6" style="width:100%;background:#0d1721;color:#e8f0f5"></textarea><label>Time basis</label><input id="timebasis" value="user_defined"><button onclick="saveScenario()">Save scenario</button><button onclick="preflight()">Preflight</button><label>Registered model adapters (multi-select)</label><select id="study-models" multiple size="7"></select><label>Model parameters JSON (object keyed by model ID)</label><textarea id="model-params" rows="8" style="width:100%;background:#0d1721;color:#e8f0f5">{}</textarea><label>Optional canonical elemental resource-accounting model JSON</label><textarea id="balance-model" rows="14" style="width:100%;background:#0d1721;color:#e8f0f5"></textarea><p class="muted">The default example uses synthetic constant fluxes. This accounts for user-specified C/N/P/O/H2O transfers; it does not calculate biological rates or growth.</p><label>Optional organism/process exchange JSON (explicit measured or assumed fluxes only)</label><textarea id="bio-exchange" rows="12" style="width:100%;background:#0d1721;color:#e8f0f5" placeholder='{"model_id":"...","duration":1,"time_unit":"day","state":{},"processes":[...]}'></textarea><p class="muted">Every organism process must declare taxon, evidence class, and explicit elemental fluxes. Sampled fluxes must cover the full study window; no growth rate, quota or gas stoichiometry is inferred.</p><label>Optional calibration/validation evidence JSON (include source_registry in this object)</label><textarea id="validation-evidence" rows="10" style="width:100%;background:#0d1721;color:#e8f0f5" placeholder='{"model_id":"...","model_revision":"...","dataset_id":"...","dataset_role":"VALIDATION","source_id":"...","calibration_dataset_ids":[],"variables":[...]}'></textarea><label>Optional validation criteria JSON keyed by variable_id</label><textarea id="validation-criteria" rows="5" style="width:100%;background:#0d1721;color:#e8f0f5" placeholder='{"biomass":{"minimum_n":10,"maximum_mae":0.1,"maximum_rmse":0.2}}'></textarea><label>Reviewer decision</label><select id="validation-review"><option value="PENDING">Pending independent review</option><option value="APPROVED">Reviewer approved threshold check</option><option value="REJECTED">Reviewer rejected</option></select><p class="muted">Evaluation computes prediction diagnostics and optional threshold outcomes. It never assigns CALIBRATED or VALIDATED maturity automatically.</p><button onclick="executeStudy()">Execute geometry + accounting + model studies + evidence checks</button><pre id="studyout">No study run.</pre></section><section class="panel"><h2>Model boundary</h2><p>This release computes component envelope geometry and typed graph integrity, and can execute the existing canonical elemental inventory-transfer ledger. The optional biological exchange ledger applies explicitly declared organism/process fluxes and audits elemental conservation; it does not calculate biological rates. The registered thermal RC adapter is a single-zone exploratory energy balance, not a validated thermal model. Pressure, structural response, CFD, FEA and life-support performance remain unavailable.</p></section>'}
function loadStudyModels(){api("/api/models").then(function(d){el("study-models").innerHTML=d.models.filter(function(m){return !!m.adapter_path}).map(function(m){return '<option value="'+esc(m.model_id)+'">'+esc(m.display_name)+' · '+esc(m.execution_profile)+' · '+esc(m.maturity)+'</option>'}).join("")}).catch(function(e){el("studyout").textContent=e.message})}
function selectedStudyModels(){var params=JSON.parse(el("model-params").value||"{}");if(!params||typeof params!=="object"||Array.isArray(params))throw Error("Model parameters must be an object");return Array.from(el("study-models").selectedOptions).map(function(o){var p=params[o.value]||{};return {model_id:o.value,params:p.params||p,context:p.context||{},timeout_seconds:p.timeout_seconds||120}})}
function balanceTemplate(){return {"model_id":"synthetic-algae-crop-carbon-ledger","duration":1,"time_unit":"day","state":{"state_id":"synthetic-carbon-state","state_version":"1.0","pools":[{"pool_id":"dic-carbon","resource_id":"C","quantity":1,"unit":"kg","evidence_class":"SYNTHETIC"},{"pool_id":"algae-carbon","resource_id":"C","quantity":0.5,"unit":"kg","evidence_class":"SYNTHETIC"},{"pool_id":"crop-carbon","resource_id":"C","quantity":0.3,"unit":"kg","evidence_class":"SYNTHETIC"}]},"fluxes":[{"flux_id":"dic-to-algae","resource_id":"C","source_pool":"dic-carbon","destination_pool":"algae-carbon","rate":0.1,"rate_unit":"kg/day","evidence_class":"SYNTHETIC","process_id":"algae-loop"},{"flux_id":"algae-to-crop","resource_id":"C","source_pool":"algae-carbon","destination_pool":"crop-carbon","rate":0.01,"rate_unit":"kg/day","evidence_class":"SYNTHETIC","process_id":"algae-crop-transfer"}]}}
function loadScenarioBoundary(){var s=project.scenarios.find(function(x){return x.scenario_id===el("scenario").value});el("boundary").value=JSON.stringify(s.boundary_conditions||{},null,2);el("timebasis").value=s.time_basis||"user_defined";if(!el("balance-model").value){var fallback=JSON.stringify(balanceTemplate(),null,2);el("balance-model").value=fallback;api("/api/templates/resource-accounting").then(function(model){if(el("balance-model").value===fallback)el("balance-model").value=JSON.stringify(model,null,2)})}}
function saveScenario(){var conditions;try{conditions=JSON.parse(el("boundary").value)}catch(e){return alert("Boundary conditions must be valid JSON")}api("/api/projects/"+active+"/scenarios/"+el("scenario").value,"PUT",{boundary_conditions:conditions,time_basis:el("timebasis").value}).then(function(){openProject(active)}).catch(alert)}
function preflight(){var selected;try{selected=selectedStudyModels()}catch(e){return alert(e.message)}api("/api/projects/"+active+"/preflight","POST",{scenario_id:el("scenario").value,selected_models:selected}).then(function(d){el("studyout").textContent=JSON.stringify(d,null,2)}).catch(alert)}
function executeStudy(){var balance=null,biological=null,evidence=null,criteria=null,selected;try{if(el("balance-model").value.trim())balance=JSON.parse(el("balance-model").value);if(el("bio-exchange").value.trim())biological=JSON.parse(el("bio-exchange").value);if(el("validation-evidence").value.trim())evidence=JSON.parse(el("validation-evidence").value);if(el("validation-criteria").value.trim())criteria=JSON.parse(el("validation-criteria").value);selected=selectedStudyModels()}catch(e){return alert("Study inputs are invalid: "+e.message)}api("/api/projects/"+active+"/runs","POST",{scenario_id:el("scenario").value,coupled_balance:balance,biological_exchange:biological,validation_evidence:evidence,validation_criteria:criteria,validation_reviewer_decision:el("validation-review").value,selected_models:selected}).then(function(d){el("studyout").textContent=JSON.stringify(d,null,2);tab="runs";render()}).catch(alert)}
function runs(){return '<section class="panel"><h2>Immutable run receipts</h2><div id="compare-controls"></div><pre id="compare-result"></pre><div id="runlist">Loading…</div></section>'}
function compareRuns(){api("/api/projects/"+active+"/compare?left="+el("left-run").value+"&right="+el("right-run").value).then(function(d){el("compare-result").textContent=JSON.stringify(d,null,2)}).catch(alert)}
function accountingTable(r){if(!r.resource_accounting)return '<p class="muted">No resource-accounting run attached.</p>';var a=r.resource_accounting.result;var rows=Object.keys(a.resource_balances).map(function(k){var b=a.resource_balances[k];return '<tr><td>'+esc(k)+'</td><td>'+b.initial_total_kg.toExponential(5)+'</td><td>'+b.final_total_kg.toExponential(5)+'</td><td>'+b.external_net_kg.toExponential(5)+'</td><td>'+b.residual_kg.toExponential(3)+'</td></tr>'}).join("");return '<p class="'+(a.conservation_passed?'status':'warning')+'">Conservation audit: '+(a.conservation_passed?'PASSED':'FAILED')+'</p><table><tr><th>Resource</th><th>Initial kg</th><th>Final kg</th><th>External kg</th><th>Residual kg</th></tr>'+rows+'</table><small>'+esc(r.resource_accounting.interpretation)+'</small>'}
function modelRunTable(r){if(!r.model_runs||!r.model_runs.length)return '<p class="muted">No registered model adapters were selected for this run.</p>';return '<h3>Registered model executions · '+esc(r.execution_status||"unknown")+'</h3><table><tr><th>Model</th><th>Status</th><th>Maturity</th><th>Profile</th><th>Request SHA-256</th><th>Result SHA-256</th></tr>'+r.model_runs.map(function(m){return '<tr><td>'+esc(m.display_name||m.model_id)+'</td><td>'+esc(m.status)+'</td><td>'+esc(m.maturity)+'</td><td>'+esc(m.execution_profile)+'</td><td><small>'+esc(m.request_sha256||"—")+'</small></td><td><small>'+esc(m.result_sha256||"—")+'</small></td></tr>'}).join("")+'</table>'}
function biologicalExchangeTable(r){if(!r.biological_exchange)return '<p class="muted">No organism/process exchange ledger attached.</p>';var b=r.biological_exchange;var processes=b.result.processes||[];return '<h3>Organism/process exchange · '+esc(b.evidence_status)+'</h3><p>Conservation audit: '+(b.result.conservation_passed?'PASSED':'FAILED')+' · '+processes.length+' processes · result SHA-256 '+esc(b.result_hash)+'</p><table><tr><th>Process</th><th>Taxon</th><th>Type</th><th>Evidence</th><th>Fluxes</th></tr>'+processes.map(function(p){return '<tr><td>'+esc(p.process_id)+'</td><td>'+esc(p.taxon)+'</td><td>'+esc(p.process_type)+'</td><td>'+esc(p.evidence_class)+'</td><td>'+p.flux_ids.length+'</td></tr>'}).join('')+'</table><small>'+esc(b.result.interpretation)+'</small>'}
function modelEvaluationTable(r){if(!r.model_evaluation)return '<p class="muted">No calibration/validation evidence evaluation attached.</p>';var e=r.model_evaluation;var v=e.evaluation;var gate=e.validation_gate;return '<h3>Prediction evidence · '+esc(v.assessment_status)+'</h3><p>Model '+esc(v.model_id)+' @ '+esc(v.model_revision)+' · Dataset '+esc(v.dataset_id)+' · Source '+esc(v.source_id)+'</p><table><tr><th>Variable</th><th>n</th><th>Bias</th><th>MAE</th><th>RMSE</th></tr>'+v.metrics.map(function(m){return '<tr><td>'+esc(m.variable_id)+' ('+esc(m.unit)+')</td><td>'+m.n+'</td><td>'+m.bias.toPrecision(4)+'</td><td>'+m.mae.toPrecision(4)+'</td><td>'+m.rmse.toPrecision(4)+'</td></tr>'}).join('')+'</table>'+(gate?'<p>Acceptance gate: '+esc(gate.status)+' · reviewer: '+esc(gate.reviewer_decision)+' · maturity change: NONE</p>':'')}
function loadRuns(){api("/api/projects/"+active+"/runs").then(function(d){el("compare-controls").innerHTML=d.runs.length>1?'<div class="row"><select id="left-run">'+d.runs.map(function(r){return '<option value="'+r.run_id+'">'+r.run_id+'</option>'}).join("")+'</select><select id="right-run">'+d.runs.map(function(r){return '<option value="'+r.run_id+'">'+r.run_id+'</option>'}).join("")+'</select><button onclick="compareRuns()">Compare runs</button></div>':'<small>Create at least two runs to compare design results.</small>';el("runlist").innerHTML=d.runs.map(function(r){return '<div class="item"><b>'+esc(r.run_id)+'</b> <span class="status">'+esc(r.maturity)+'</span><br><small>'+esc(r.created_at)+' · revision '+esc(r.design_revision_id)+'</small>'+accountingTable(r)+biologicalExchangeTable(r)+modelEvaluationTable(r)+modelRunTable(r)+'<details><summary>Full results, model inputs/outputs and receipt hash</summary><pre>'+esc(JSON.stringify({results:r.results,resource_accounting:r.resource_accounting||null,biological_exchange:r.biological_exchange||null,model_evaluation:r.model_evaluation||null,model_runs:r.model_runs||[],execution_status:r.execution_status||"not_applicable",design_snapshot:r.design_snapshot,scenario_snapshot:r.scenario_snapshot,receipt_sha256:r.receipt_sha256,limitations:r.limitations},null,2))+'</pre></details></div>'}).join("")||'<small>No runs yet.</small>'}).catch(function(e){el("runlist").textContent=e.message})}
refresh();
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
 store: ProjectStore
 data_root: Path
 def log_message(self,fmt,*args): print("GAIAGENESIS",self.address_string(),fmt%args)
 def send_data(self,status,data,kind="application/json; charset=utf-8"):
  body=data if isinstance(data,bytes) else json.dumps(data,ensure_ascii=False).encode()
  self.send_response(status);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(body)));self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(body)
 def body(self):
  length=int(self.headers.get("Content-Length","0"))
  if length>55*1024*1024: raise ValueError("Request body exceeds 55 MB")
  return json.loads(self.rfile.read(length)) if length else {}
 def do_GET(self):
  parsed=urlparse(self.path);parts=[unquote(x) for x in parsed.path.strip("/").split("/") if x]
  try:
   if parsed.path=="/cad" or parsed.path.startswith("/cad/"):
    dist=(Path(__file__).resolve().parents[3]/"frontend"/"cad"/"dist").resolve()
    relative="index.html" if parsed.path in ("/cad","/cad/") else parsed.path.removeprefix("/cad/").lstrip("/")
    target=(dist/relative).resolve()
    if not target.is_relative_to(dist) or not target.is_file():
     if not dist.exists():
      return self.send_data(503,b"<!doctype html><title>CAD workbench not built</title><h1>CAD workbench not built</h1><p>Run the build steps in frontend/cad/README.md, then reload this page.</p>","text/html; charset=utf-8")
     return self.send_data(404,{"error":"CAD asset not found"})
    kind=mimetypes.guess_type(target.name)[0] or "application/octet-stream"
    if target.suffix.lower()==".wasm":kind="application/wasm"
    return self.send_data(200,target.read_bytes(),kind)
   if parsed.path=="/":return self.send_data(200,HTML.encode(),"text/html; charset=utf-8")
   if parsed.path=="/api/projects":return self.send_data(200,{"projects":self.store.list(),"catalogue":component_categories()})
   if parsed.path=="/api/models":return self.send_data(200,{"models":list_models()})
   if parsed.path=="/api/templates/resource-accounting":
    example=json.loads(files("gaiagenesis.examples").joinpath("algae_crop_synthetic.json").read_text(encoding="utf-8"))
    return self.send_data(200,example)
   if len(parts)>=3 and parts[:2]==["api","projects"]:
    pid=parts[2];project=self.store.load(pid)
    if len(parts)==3:return self.send_data(200,{"project":project})
    if parts[3]=="export":return self.send_data(200,project,"application/json; charset=utf-8")
    if len(parts)==6 and parts[3]=="cad-artifacts":
     from re import fullmatch
     artifact_id,filename=parts[4],parts[5]
     if not fullmatch(r"cad-[a-f0-9]{24}",artifact_id) or filename not in ("manifest.json","model.step","display.stl","solver_mesh.msh","solver_mesh.vtu","solver_mesh.inp"):raise ValueError("Invalid CAD artifact reference")
     artifact_root=(self.data_root/pid/"cad"/"artifacts").resolve()
     matches=[item for item in artifact_root.iterdir() if item.is_dir() and item.name.startswith(artifact_id[4:])] if artifact_root.exists() else []
     if not matches:return self.send_data(404,{"error":"CAD artifact not found"})
     target=(matches[0]/filename).resolve()
     if not target.is_relative_to(artifact_root) or not target.is_file():return self.send_data(404,{"error":"CAD artifact file not found"})
     kind="application/step" if filename.endswith(".step") else "model/stl" if filename.endswith(".stl") else "application/json" if filename.endswith(".json") else "application/octet-stream"
     return self.send_data(200,target.read_bytes(),kind)
    if parts[3]=="assemblies":
     records=project.get("extensions",{}).get("gaiagenesis.cad",{}).get("assemblies",{})
     return self.send_data(200,{"assemblies":records})
    if parts[3]=="geometry":return self.send_data(200,geometry_report(project))
    if parts[3]=="preflight":return self.send_data(200,preflight(project,parse_qs(parsed.query).get("scenario_id",[None])[0]))
    if parts[3]=="runs":
     d=self.data_root/pid/"runs";runs=[json.loads(p.read_text()) for p in d.glob("run-*.json")] if d.exists() else [];runs.sort(key=lambda r:r["created_at"])
     return self.send_data(200,{"runs":runs})
    if parts[3]=="compare":
     from re import fullmatch
     query=parse_qs(parsed.query);left=query.get("left",[""])[0];right=query.get("right",[""])[0]
     if not fullmatch(r"run-[a-f0-9]{12}",left) or not fullmatch(r"run-[a-f0-9]{12}",right):raise ValueError("Two valid run IDs are required")
     root=self.data_root/pid/"runs";a=json.loads((root/(left+".json")).read_text());b=json.loads((root/(right+".json")).read_text())
     comparison={"left":left,"right":right,"left_volume_m3":a["results"]["total_component_envelope_volume_m3"],"right_volume_m3":b["results"]["total_component_envelope_volume_m3"],"difference_m3":b["results"]["total_component_envelope_volume_m3"]-a["results"]["total_component_envelope_volume_m3"],"same_design":a["design_hash"]==b["design_hash"],"interpretation":"COMPARISON_OF_GEOMETRY_AND_OPTIONAL_RESOURCE_LEDGER_RESULTS_ONLY"}
     left_account=a.get("resource_accounting",{}).get("result");right_account=b.get("resource_accounting",{}).get("result")
     if left_account and right_account:
      lp={pool["pool_id"]:pool["quantity_kg"] for pool in left_account["final_state"]["pools"]};rp={pool["pool_id"]:pool["quantity_kg"] for pool in right_account["final_state"]["pools"]}
      comparison["resource_pool_differences_kg"]={key:rp[key]-lp[key] for key in sorted(set(lp)&set(rp))}
      lb=left_account["resource_balances"];rb=right_account["resource_balances"]
      comparison["resource_total_differences_kg"]={key:rb[key]["final_total_kg"]-lb[key]["final_total_kg"] for key in sorted(set(lb)&set(rb))}
      comparison["resource_comparison_status"]="AVAILABLE"
     else:comparison["resource_comparison_status"]="NOT_AVAILABLE_BOTH_RUNS_REQUIRE_RESOURCE_ACCOUNTING"
     return self.send_data(200,comparison)
   return self.send_data(404,{"error":"Not found"})
  except Exception as e:return self.send_data(400,{"error":str(e)})
 def do_POST(self):
  try:
   body=self.body();parts=[unquote(x) for x in urlparse(self.path).path.strip("/").split("/") if x]
   if parts==["api","sketch","solve"]:
    return self.send_data(200,solve_sketch(body))
   if parts==["api","import"]:
    p=body;self.store.create(p);return self.send_data(201,{"project":p})
   if parts==["api","projects"]:
    p=new_project(body.get("name",""),body.get("project_id",""),body.get("template","blank"),body.get("objective",""));self.store.create(p);return self.send_data(201,{"project":p})
   if len(parts)==4 and parts[:2]==["api","projects"] and parts[3]=="revisions":
    p=self.store.load(parts[2]);r=create_design_revision(p,body.get("label","Design variant"),body.get("change_summary",""));self.store.save(p);return self.send_data(201,{"revision":r})
   if len(parts)==4 and parts[:2]==["api","projects"] and parts[3]=="requirements":
    p=self.store.load(parts[2]);q=add_requirement(p,body.get("statement",""),body.get("category","functional"),body.get("priority","should"),body.get("acceptance_criteria",""),body.get("verification_method","not_defined"));self.store.save(p);return self.send_data(201,{"requirement":q})
   if len(parts)==4 and parts[:2]==["api","projects"] and parts[3]=="components":
    p=self.store.load(parts[2]);c=add_component(p,body["category"],body.get("name") or None);self.store.save(p);return self.send_data(201,{"component":c})
   if len(parts)==4 and parts[:2]==["api","projects"] and parts[3]=="connections":
    p=self.store.load(parts[2]);c=connect_components(p,body["source_component_id"],body["source_port_id"],body["target_component_id"],body["target_port_id"]);self.store.save(p);return self.send_data(201,{"connection":c})
   if len(parts)==6 and parts[:2]==["api","projects"] and parts[3]=="components" and parts[5]=="sketches":
    p=self.store.load(parts[2]);sketch=body.get("sketch",body);solution=solve_sketch(sketch)
    if not any(item["component_id"]==parts[4] for item in current_revision(p)["components"]):raise ValueError("Unknown component for sketch")
    create_design_revision(p,"Add constrained sketch","Stored a 2-D sketch definition and solver receipt.")
    component=next(item for item in current_revision(p)["components"] if item["component_id"]==parts[4])
    component.setdefault("parameters",{}).setdefault("cad_sketches",[]).append({"sketch":sketch,"solution":solution})
    self.store.save(p);return self.send_data(201,{"solution":solution,"design_revision_id":p["current_design_revision"]})
   if len(parts)==4 and parts[:2]==["api","projects"] and parts[3]=="assemblies":
    p=self.store.load(parts[2]);component_ids={item["component_id"] for item in current_revision(p)["components"]}
    assembly=validate_assembly(body,component_ids)
    create_design_revision(p,"Define CAD assembly","Stored validated rigid-body placements and assembly mate definitions.")
    assembly["assembly_id"]="assembly-"+__import__("uuid").uuid4().hex[:10]
    assembly["design_revision_id"]=p["current_design_revision"]
    extension=p.setdefault("extensions",{}).setdefault("gaiagenesis.cad",{}).setdefault("assemblies",{})
    extension[p["current_design_revision"]]=assembly
    self.store.save(p);return self.send_data(201,{"assembly":assembly,"design_revision_id":p["current_design_revision"]})
   if len(parts)==4 and parts[:2]==["api","projects"] and parts[3]=="cad-artifacts":
    p=self.store.load(parts[2]);component_id=body.get("component_id");geometry=body.get("geometry")
    if not isinstance(component_id,str) or not isinstance(geometry,dict):raise ValueError("component_id and geometry object are required")
    if not any(item["component_id"]==component_id for item in current_revision(p)["components"]):raise ValueError("Unknown component for CAD artifact")
    artifact=persist_cad_artifacts(self.data_root,parts[2],component_id,body)
    update_component_geometry(p,component_id,geometry)
    component=next(c for c in current_revision(p)["components"] if c["component_id"]==component_id)
    component["geometry"]["cad_artifact"]={"artifact_id":artifact["artifact_id"],"artifact_sha256":artifact["artifact_sha256"],"manifest_path":artifact["storage_relative_path"]+"/manifest.json","brep_sha256":artifact["brep"]["sha256"],"display_mesh_sha256":artifact["display_mesh"]["sha256"]}
    self.store.save(p)
    return self.send_data(201,{"artifact":artifact,"design_revision_id":p["current_design_revision"]})
   if len(parts)==4 and parts[:2]==["api","projects"] and parts[3]=="preflight":
    p=self.store.load(parts[2]);return self.send_data(200,preflight(p,body.get("scenario_id"),body.get("selected_models",[])))
   if len(parts)==4 and parts[:2]==["api","projects"] and parts[3]=="runs":
    p=self.store.load(parts[2]);return self.send_data(201,execute_design_study(p,self.data_root,body.get("scenario_id"),body.get("coupled_balance"),body.get("selected_models",[]),biological_exchange_input=body.get("biological_exchange"),validation_evidence_input=body.get("validation_evidence"),validation_criteria=body.get("validation_criteria"),validation_reviewer_decision=body.get("validation_reviewer_decision","PENDING")))
   return self.send_data(404,{"error":"Not found"})
  except Exception as e:return self.send_data(400,{"error":str(e)})
 def do_PUT(self):
  try:
   body=self.body();parts=[unquote(x) for x in urlparse(self.path).path.strip("/").split("/") if x]
   if len(parts)==5 and parts[:2]==["api","projects"] and parts[3]=="scenarios":
    p=self.store.load(parts[2]);s=update_scenario(p,parts[4],body.get("boundary_conditions",{}),body.get("time_basis"));self.store.save(p);return self.send_data(200,{"scenario":s})
   if len(parts)==6 and parts[:2]==["api","projects"] and parts[3]=="components" and parts[5]=="geometry":
    p=self.store.load(parts[2]);g=update_component_geometry(p,parts[4],body);self.store.save(p);return self.send_data(200,{"geometry":g})
   return self.send_data(404,{"error":"Not found"})
  except Exception as e:return self.send_data(400,{"error":str(e)})

def serve(host="127.0.0.1",port=8765,data_dir="data/workspace"):
 root=Path(data_dir).expanduser().resolve();handler=type("GAIAGENESISHandler",(Handler,),{"store":ProjectStore(root/"projects"),"data_root":root})
 server=ThreadingHTTPServer((host,port),handler);print(f"GAIAGENESIS Engineering Preview: http://{host}:{port}");print("Loopback-only by default. Press Ctrl+C to stop.")
 try:server.serve_forever()
 except KeyboardInterrupt:print("\\nStopping GAIAGENESIS.")
 finally:server.server_close()
