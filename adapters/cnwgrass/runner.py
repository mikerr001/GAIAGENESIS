"""Isolated CNW-Grass ADEL-Wheat reference-profile adapter."""
from __future__ import annotations
import json,math,sys,tempfile,shutil,traceback,contextlib,os
from pathlib import Path
from typing import Any,Callable
from gaiagenesis.adapters.contracts import CONTRACT_VERSION,validate_request
SOURCE_REVISION="b1967a170582bacf99c84646b9c7177ba732ef07"
SCENARIO_ID="wheat_vegetative_hydraulics_reference"
TABLES={"axes":"axes_outputs.csv","elements":"elements_outputs.csv","hiddenzones":"hiddenzones_outputs.csv","organs":"organs_outputs.csv","soils":"soils_outputs.csv"}
@contextlib.contextmanager
def _redirect_all_model_output():
    """Route Python and native fd-1 model logs to stderr during execution."""
    sys.stdout.flush()
    saved_fd=os.dup(1)
    try:
        os.dup2(2,1)
        with contextlib.redirect_stdout(sys.stderr):
            yield
    finally:
        sys.stderr.flush()
        os.dup2(saved_fd,1)
        os.close(saved_fd)
def _validate(c:Any)->dict:
    required={"scenario_id","simulation_stop_hour_exclusive","stored_times","hydraulics","stomatal_model_name","tillers_replications","heterogeneous_canopy","evidence_class"}
    if not isinstance(c,dict) or set(c)!=required: raise ValueError("CNW-Grass config has invalid fields.")
    if c["scenario_id"]!=SCENARIO_ID: raise ValueError("Only the pinned ADEL-Wheat vegetative hydraulics reference profile is currently admitted.")
    n=c["simulation_stop_hour_exclusive"]
    if isinstance(n,bool) or not isinstance(n,int) or not 2<=n<=2500: raise ValueError("simulation_stop_hour_exclusive must be an integer from 1 to 2500.")
    times=c["stored_times"]
    if not isinstance(times,list) or not times or any(isinstance(t,bool) or not isinstance(t,int) or not 0<=t<=n for t in times) or sorted(set(times))!=times or times[-1]!=(n-1):
        raise ValueError("stored_times must be sorted unique integer hours ending at simulation_stop_hour_exclusive.")
    if c["hydraulics"] is not True or c["stomatal_model_name"]!="hydraulics": raise ValueError("The reference profile requires hydraulics=True and stomatal_model_name='hydraulics'.")
    if c["heterogeneous_canopy"] is not True: raise ValueError("The reference profile requires heterogeneous_canopy=True.")
    reps=c["tillers_replications"]
    if not isinstance(reps,dict) or set(reps)!={"T1","T2"} or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 for v in reps.values()) or not math.isclose(sum(reps.values()),1.0,rel_tol=0,abs_tol=1e-9):
        raise ValueError("tillers_replications must contain non-negative T1/T2 weights summing to one.")
    if c["evidence_class"] not in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}: raise ValueError("evidence_class is unsupported.")
    return c
def _json_value(v):
    if hasattr(v,"item"): v=v.item()
    if isinstance(v,float) and not math.isfinite(v): return None
    if isinstance(v,(str,int,float,bool)) or v is None: return v
    return str(v)
def _serialize_tables(frames:dict[str,Any])->dict[str,Any]:
    output={}; final_times=[]
    for name,frame in frames.items():
        rows=frame.to_dict(orient="records")
        if not rows: raise ValueError(f"CNW-Grass output table {name} is empty.")
        if not all(isinstance(r,dict) and "t" in r for r in rows): raise ValueError(f"CNW-Grass output table {name} has no time index.")
        final_time=max(float(r["t"]) for r in rows); final_times.append(final_time)
        final_rows=[{k:_json_value(v) for k,v in r.items()} for r in rows if float(r["t"])==final_time]
        output[name]={"row_count":len(rows),"columns":list(frame.columns),"final_time_hours":final_time,"final_rows":final_rows}
    return {"tables":output,"final_time_hours":max(final_times)}
def _run_reference(c:dict)->dict[str,Any]:
    root=Path(__file__).resolve().parents[2]
    source=root/"tools"/"cnwgrass"
    input_source=source/"example"/"Vegetative_stages_hydraulics"/"inputs"
    if not (source/"src"/"openalea"/"cnwgrass"/"integration"/"runner.py").is_file() or not input_source.is_dir():
        raise RuntimeError("CNW-Grass submodule or pinned reference inputs are not initialized.")
    sys.path.insert(0,str(source/"src"))
    # Some OpenAlea imports and the upstream runner emit progress text to stdout.
    # Keep all upstream console output off the JSON protocol stream.
    with contextlib.redirect_stdout(sys.stderr):
        from openalea.cnwgrass.integration import runner as cnw_runner
        with tempfile.TemporaryDirectory(prefix="gaiagenesis-cnwgrass-") as tmp:
            work=Path(tmp); inputs=work/"inputs"; outputs=work/"outputs"; post=work/"postprocessing"; graphs=work/"graphs"
            shutil.copytree(input_source,inputs)
            for p in (outputs,post,graphs): p.mkdir(parents=True,exist_ok=True)
            cnw_runner.run(simulation_length=c["simulation_stop_hour_exclusive"],forced_start_time=0,run_simu=True,
              run_postprocessing=False,generate_graphs=False,run_from_outputs=False,stored_times=c["stored_times"],
              show_3Dplant=False,hydraulics=True,stomatal_model_name="hydraulics",drought_trigger=None,
              rehydration_scenario=None,optimal_growth_option=False,option_static=False,external_soil_model=False,
              tillers_replications=c["tillers_replications"],heterogeneous_canopy=True,
              INPUTS_DIRPATH=str(inputs),METEO_FILENAME="meteo_Ljutovac2002.csv",MANAGEMENT_FILENAME="management.csv",
              OUTPUTS_DIRPATH=str(outputs),POSTPROCESSING_DIRPATH=str(post),GRAPHS_DIRPATH=str(graphs))
            import pandas as pd
            frames={}
            for name,filename in TABLES.items():
                path=outputs/filename
                if not path.is_file(): raise RuntimeError(f"CNW-Grass did not produce expected output: {filename}")
                frames[name]=pd.read_csv(path)
            return frames

def execute_request(request:dict[str,Any],simulation_runner:Callable[[dict],dict]|None=None)->dict[str,Any]:
    validate_request(request)
    if set(request["params"])!={"config"}: raise ValueError("CNW-Grass adapter params must contain only config.")
    c=_validate(request["params"]["config"]); frames=(simulation_runner or _run_reference)(c)
    serialized=_serialize_tables(frames)
    return {"contract_version":CONTRACT_VERSION,"run_id":request["run_id"],"status":"success",
      "result":{"engine":"CNW-Grass","model_id":"CNW_GRASS_ADEL_WHEAT","crop_profile":"ADEL-Wheat/Soissons",
        "scenario_id":c["scenario_id"],"simulation_stop_hour_exclusive":c["simulation_stop_hour_exclusive"],
        "final_time_hours":serialized["final_time_hours"],"native_outputs":serialized["tables"]},
      "diagnostics":[
        {"severity":"warning","code":"WHEAT_REFERENCE_PROFILE_ONLY","message":"This adapter executes the pinned ADEL-Wheat/Soissons vegetative reference profile; it is not a generic crop model."},
        {"severity":"warning","code":"FIELD_SOIL_MODEL_NOT_HYDROPONIC","message":"The reference model uses field soil/root hydraulics and is not applicable to underwater hydroponic production without a separately validated model."},
        {"severity":"warning","code":"NO_PHOSPHORUS_STATE","message":"CNW-Grass models C/N/water processes but does not provide a phosphorus inventory or uptake state."},
        {"severity":"warning","code":"NOT_KENYA_CALIBRATED","message":"The pinned Ljutovac reference meteorology and management inputs are not Kenyan ASAL boundary conditions; no local calibration is claimed."}],
      "provenance":{"adapter_id":"cnwgrass","adapter_version":"0.1.0","upstream_status":"pending_admission",
        "source_repository":"https://github.com/openalea/cnwgrass","source_revision":SOURCE_REVISION,
        "source_license":"CeCILL-C","model_maturity":"IMPLEMENTED","evidence_status":"NOT_ASSESSED",
        "execution_profile":"ARCH_EXPLORE","model_scope":"ADEL-Wheat/Soissons field-grown wheat functional-structural model"}}
def main()->int:
    try:
        request=json.load(sys.stdin)
        with _redirect_all_model_output():
            result=execute_request(request)
        sys.stdout.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n")
        return 0
    except Exception as exc:
        traceback.print_exc(file=sys.stderr)
        sys.stderr.write(f"CNW-Grass adapter failed closed: {type(exc).__name__}: {exc}\n")
        return 2

if __name__=="__main__": raise SystemExit(main())
