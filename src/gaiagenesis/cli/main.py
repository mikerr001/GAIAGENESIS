"""Command-line entry point for scenario, inventory, network and coupled-resource tools."""
from __future__ import annotations
import argparse,json,sys
from pathlib import Path
from gaiagenesis import __version__
from gaiagenesis.core.errors import GAIAGENESISException
from gaiagenesis.core.runner import canonical_hash,execute_reference_run,write_run
from gaiagenesis.core.uncertainty import Interval,InventoryUncertaintyInput,propagate_inventory_interval
from gaiagenesis.coupling.network import run_inventory_network
from gaiagenesis.coupling.balance import run_coupled_balance
from gaiagenesis.models.reaction_extent import calculate_reaction_extent
from gaiagenesis.provenance.registry import read_source_registry
from gaiagenesis.scenarios.validation import read_scenario
def build_parser():
    p=argparse.ArgumentParser(prog="gaiagenesis",description="GAIAGENESIS analytical and coupling tools")
    sub=p.add_subparsers(dest="command",required=True)
    v=sub.add_parser("validate"); v.add_argument("scenario"); v.add_argument("--source-registry",default="data/source_registry.json")
    s=sub.add_parser("validate-sources"); s.add_argument("registry",nargs="?",default="data/source_registry.json")
    r=sub.add_parser("run"); r.add_argument("scenario"); r.add_argument("--output-dir",default="results/runs/latest"); r.add_argument("--git-commit",default="UNKNOWN"); r.add_argument("--source-registry",default="data/source_registry.json")
    n=sub.add_parser("network"); n.add_argument("model"); n.add_argument("--output",default="results/network/latest.json"); n.add_argument("--source-registry",default="data/source_registry.json")
    c=sub.add_parser("couple"); c.add_argument("model"); c.add_argument("--output",default="results/coupled/latest.json"); c.add_argument("--source-registry",default="data/source_registry.json")
    x=sub.add_parser("reaction"); x.add_argument("model"); x.add_argument("--output",default="results/reactions/latest.json"); x.add_argument("--source-registry",default="data/source_registry.json")
    b=sub.add_parser("bounds"); b.add_argument("scenario"); b.add_argument("intervals"); b.add_argument("--output",default="results/analysis/inventory-bounds.json"); b.add_argument("--source-registry",default="data/source_registry.json")
    models=sub.add_parser("models",help="List registered model capabilities and evidence boundaries"); models.add_argument("--scenario-domain"); models.add_argument("--capability")
    mr=sub.add_parser("run-model",help="Execute a registered upstream model adapter"); mr.add_argument("model_id"); mr.add_argument("request"); mr.add_argument("--output"); mr.add_argument("--timeout",type=float,default=120.0)
    ev=sub.add_parser("evaluate",help="Compute evidence-linked calibration/validation prediction metrics"); ev.add_argument("evidence"); ev.add_argument("--source-registry",default="data/source_registry.json"); ev.add_argument("--criteria"); ev.add_argument("--reviewer-decision",choices=("PENDING","APPROVED","REJECTED"),default="PENDING"); ev.add_argument("--output",default="results/evidence/latest.json")
    ds=sub.add_parser("datasets",help="List and retrieve approved public research datasets"); dss=ds.add_subparsers(dest="datasets_command",required=True)
    dl=dss.add_parser("list"); dl.add_argument("--catalog",default="data/research_dataset_catalog.json")
    df=dss.add_parser("fetch"); df.add_argument("dataset_ids",nargs="+"); df.add_argument("--catalog",default="data/research_dataset_catalog.json"); df.add_argument("--output-dir",default="data/raw/research"); df.add_argument("--timeout",type=float,default=30.0); df.add_argument("--max-bytes",type=int,default=10*1024*1024)
    dv=dss.add_parser("verify"); dv.add_argument("--output-dir",default="data/raw/research")
    da=dss.add_parser("analyze-series4a"); da.add_argument("--raw-dir",default="data/raw/research"); da.add_argument("--output-dir",default="data/processed/research/bcodmo-series4a")
    iz=dss.add_parser("inspect-zenodo"); iz.add_argument("record_id"); iz.add_argument("--timeout",type=float,default=30.0)
    fz=dss.add_parser("fetch-zenodo"); fz.add_argument("record_id"); fz.add_argument("--files",nargs="+",required=True); fz.add_argument("--output-dir",default="data/raw/research"); fz.add_argument("--timeout",type=float,default=60.0); fz.add_argument("--max-bytes",type=int,default=20*1024*1024)
    iza=dss.add_parser("inspect-zenodo-archive"); iza.add_argument("record_id"); iza.add_argument("--archive-file",required=True); iza.add_argument("--timeout",type=float,default=180.0); iza.add_argument("--max-archive-bytes",type=int,default=1_000_000_000)
    fza=dss.add_parser("fetch-zenodo-archive"); fza.add_argument("record_id"); fza.add_argument("--archive-file",required=True); fza.add_argument("--members",nargs="+",required=True); fza.add_argument("--output-dir",default="data/raw/research"); fza.add_argument("--timeout",type=float,default=180.0); fza.add_argument("--max-archive-bytes",type=int,default=1_000_000_000); fza.add_argument("--max-member-bytes",type=int,default=50*1024*1024); fza.add_argument("--max-selected-files",type=int,default=20)
    iff=dss.add_parser("inspect-figshare"); iff.add_argument("article_id"); iff.add_argument("--timeout",type=float,default=30.0)
    ff=dss.add_parser("fetch-figshare"); ff.add_argument("article_id"); ff.add_argument("--files",nargs="+",required=True); ff.add_argument("--output-dir",default="data/raw/research"); ff.add_argument("--timeout",type=float,default=60.0); ff.add_argument("--max-bytes",type=int,default=20*1024*1024)
    fo=dss.add_parser("fetch-openei-ufs2",help="Retrieve the fixed allow-list of 14 ATP3 UFS-2 OpenEI files"); fo.add_argument("--output-dir",default="data/raw/research"); fo.add_argument("--timeout",type=float,default=60.0); fo.add_argument("--max-file-bytes",type=int,default=15_000_000); fo.add_argument("--max-total-bytes",type=int,default=18_000_000)
    an=dss.add_parser("analyze-openei-ufs2",help="Profile and reconcile the acquired ATP3 UFS-2 files"); an.add_argument("--raw-dir",default="data/raw/research"); an.add_argument("--output-dir",default="data/processed/research/atp3-ufs2")
    web=sub.add_parser("serve",help="Start the local browser engineering workspace"); web.add_argument("--host",default="127.0.0.1"); web.add_argument("--port",type=int,default=8765); web.add_argument("--data-dir",default="data/workspace")
    return p
def _json(path):
    try: return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise ValueError(f"Unable to read JSON file {path}: {exc}") from exc
def _write(data,path):
    out=Path(path); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n",encoding="utf-8"); return out
def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        if args.command=="serve":
            from gaiagenesis.app.web import serve
            serve(args.host,args.port,args.data_dir); return 0
        if args.command=="validate-sources":
            reg=read_source_registry(args.registry); print(f"VALID SOURCE REGISTRY: {len(reg['records'])} records"); return 0
        if args.command=="models":
            from gaiagenesis.models.registry import list_models
            print(json.dumps({"models":list_models(scenario_domain=args.scenario_domain,capability=args.capability)},indent=2,sort_keys=True)); return 0
        if args.command=="run-model":
            from gaiagenesis.orchestrator.model_runner import run_registered_model
            result=run_registered_model(args.model_id,_json(args.request),timeout_seconds=args.timeout)
            if args.output:
                out=_write(result,args.output); print(f"MODEL RUN: {result['run_id']} ({result['status']})"); print(f"OUTPUT: {out.resolve()}")
            else: print(json.dumps(result,indent=2,sort_keys=True))
            return 0 if result["status"]=="success" else 3
        if args.command=="datasets":
            from gaiagenesis.research.dataset_ingestion import read_dataset_catalog, fetch_research_datasets
            if args.datasets_command=="list":
                catalog=read_dataset_catalog(args.catalog)
                print(json.dumps({"sources":catalog["sources"]},indent=2,sort_keys=True))
                return 0
            if args.datasets_command=="verify":
                from gaiagenesis.research.dataset_ingestion import verify_retrieval_manifest
                result=verify_retrieval_manifest(args.output_dir)
                print(json.dumps(result,indent=2,sort_keys=True))
                return 0
            if args.datasets_command=="analyze-series4a":
                from gaiagenesis.research.bcodmo_series4a import analyze_bcodmo_series4a
                result=analyze_bcodmo_series4a(args.raw_dir,args.output_dir)
                print(json.dumps(result,indent=2,sort_keys=True))
                return 0
            if args.datasets_command == "analyze-openei-ufs2":
                from gaiagenesis.research.atp3_ufs2 import profile_ufs2_dataset, write_ufs2_profile
                profile = profile_ufs2_dataset(raw_dir=args.raw_dir)
                outputs = write_ufs2_profile(profile, args.output_dir)
                print(json.dumps({"status": profile["status"], "outputs": outputs, "retrieval": profile["retrieval"]}, indent=2, sort_keys=True))
                return 0
            if args.datasets_command == "fetch-openei-ufs2":
                from gaiagenesis.research.repository_ingestion import fetch_openei_ufs2
                result = fetch_openei_ufs2(
                    output_dir=args.output_dir, timeout=args.timeout,
                    max_file_bytes=args.max_file_bytes, max_total_bytes=args.max_total_bytes,
                )
                print(json.dumps(result, indent=2, sort_keys=True))
                return 0
            if args.datasets_command in {"inspect-zenodo","inspect-zenodo-archive","inspect-figshare","fetch-zenodo","fetch-zenodo-archive","fetch-figshare"}:
                from gaiagenesis.research.repository_ingestion import (
                    inspect_zenodo_record, inspect_zenodo_archive_members, inspect_figshare_article,
                    fetch_zenodo_files, fetch_zenodo_archive_members, fetch_figshare_files,
                )
                if args.datasets_command=="inspect-zenodo":
                    result=inspect_zenodo_record(args.record_id,timeout=args.timeout)
                elif args.datasets_command=="inspect-zenodo-archive":
                    result=inspect_zenodo_archive_members(args.record_id,args.archive_file,timeout=args.timeout,max_archive_bytes=args.max_archive_bytes)
                elif args.datasets_command=="inspect-figshare":
                    result=inspect_figshare_article(args.article_id,timeout=args.timeout)
                elif args.datasets_command=="fetch-zenodo":
                    result=fetch_zenodo_files(args.record_id,args.files,output_dir=args.output_dir,timeout=args.timeout,max_bytes=args.max_bytes)
                elif args.datasets_command=="fetch-zenodo-archive":
                    result=fetch_zenodo_archive_members(
                        args.record_id,args.archive_file,args.members,output_dir=args.output_dir,
                        timeout=args.timeout,max_archive_bytes=args.max_archive_bytes,
                        max_member_bytes=args.max_member_bytes,
                        max_selected_files=args.max_selected_files,
                    )
                else:
                    result=fetch_figshare_files(args.article_id,args.files,output_dir=args.output_dir,timeout=args.timeout,max_bytes=args.max_bytes)
                print(json.dumps(result,indent=2,sort_keys=True))
                return 0
            result=fetch_research_datasets(
                args.dataset_ids, catalog_path=args.catalog, output_dir=args.output_dir,
                timeout=args.timeout, max_bytes=args.max_bytes,
            )
            print(json.dumps(result,indent=2,sort_keys=True))
            return 0
        registry=read_source_registry(args.source_registry)
        if args.command=="evaluate":
            from gaiagenesis.verification.model_evaluation import evaluate_prediction_evidence, evaluate_validation_gate
            evaluation=evaluate_prediction_evidence(_json(args.evidence),registry)
            result={"evaluation":evaluation}
            if args.criteria:
                result["validation_gate"]=evaluate_validation_gate(evaluation,_json(args.criteria),args.reviewer_decision)
            out=_write(result,args.output); print(f"EVIDENCE METRICS: {evaluation['assessment_status']}"); print(f"OUTPUT: {out.resolve()}"); return 0
        if args.command=="network":
            model=_json(args.model); result=run_inventory_network(model,source_registry=registry).to_dict()
            result.update({"model_sha256":canonical_hash(model),"software_version":__version__,"output_contract":"gaiagenesis.network-result/1.0"})
            out=_write(result,args.output); print(f"CONSERVATION PASSED: {result['conservation_passed']}"); print(f"OUTPUT: {out.resolve()}"); return 0 if result["conservation_passed"] else 3
        if args.command=="couple":
            model=_json(args.model); result=run_coupled_balance(model,source_registry=registry).to_dict()
            result.update({"model_sha256":canonical_hash(model),"software_version":__version__,"output_contract":"gaiagenesis.coupled-resource-balance/1.0"})
            out=_write(result,args.output); print(f"RESOURCE CONSERVATION PASSED: {result['conservation_passed']}"); print(f"OUTPUT: {out.resolve()}"); return 0 if result["conservation_passed"] else 3
        if args.command=="reaction":
            model=_json(args.model); result=calculate_reaction_extent(model,source_registry=registry).to_dict()
            result.update({"model_sha256":canonical_hash(model),"software_version":__version__,"output_contract":"gaiagenesis.reaction-extent-result/1.0"})
            out=_write(result,args.output); print(f"MASS CLOSURE PASSED: {result['mass_balance_passed']}"); print(f"OUTPUT: {out.resolve()}"); return 0 if result["mass_balance_passed"] else 3
        scenario=read_scenario(args.scenario,source_registry=registry)
        if args.command=="validate": print(f"VALID: {scenario['scenario_id']} ({scenario['scenario_family']})"); return 0
        if args.command=="run":
            bundle=execute_reference_run(scenario,git_commit=args.git_commit); out=write_run(bundle,args.output_dir)
            print(f"COMPLETED: {bundle.run['run_id']}"); print(f"OUTPUT: {out.resolve()}"); return 0
        if args.command=="bounds":
            try: raw=_json(args.intervals)
            except ValueError as exc: raise ValueError(f"Unable to read interval bounds JSON: {exc}") from exc
            required={"initial_quantity","input_rate","output_rate","elapsed_time"}
            if not isinstance(raw,dict) or set(raw)!=required: raise ValueError(f"Interval bounds must contain exactly: {', '.join(sorted(required))}.")
            for key,val in raw.items():
                if not isinstance(val,dict) or set(val)!={"lower","upper"}: raise ValueError(f"{key} must contain exactly lower and upper bounds.")
            inv=scenario["reference_inventory"]
            model=InventoryUncertaintyInput(Interval(**raw["initial_quantity"]),Interval(**raw["input_rate"]),Interval(**raw["output_rate"]),inv["rate_unit"],Interval(**raw["elapsed_time"]),inv["time_unit"],inv["inventory_unit"])
            result=propagate_inventory_interval(model).to_dict(); result.update({"scenario_id":scenario["scenario_id"],"scenario_hash_sha256":canonical_hash(scenario)})
            out=_write(result,args.output); print(f"FEASIBLE FOR ALL BOUNDS: {result['feasible_for_all_bounds']}"); print(f"OUTPUT: {out.resolve()}"); return 0
    except (GAIAGENESISException,ValueError,TypeError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); return 2
    return 2
if __name__=="__main__": raise SystemExit(main())
