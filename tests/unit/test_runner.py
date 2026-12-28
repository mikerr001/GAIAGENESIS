import json
from pathlib import Path
from gaiagenesis.core.runner import execute_reference_run,write_run
from gaiagenesis.scenarios.validation import read_scenario
ROOT=Path(__file__).resolve().parents[2]
def test_runner_output_is_analytical_and_exported(tmp_path):
    scenario=read_scenario(ROOT/"configs/underwater/reference_scenario.json")
    bundle=execute_reference_run(scenario,git_commit="test-commit")
    assert bundle.run["outputs"]["inventory"]["final_quantity"]==101.0
    out=write_run(bundle,tmp_path)
    assert {p.name for p in out.iterdir()}=={"run.json","manifest.json","inventory.csv","report.txt"}
    manifest=json.loads((out/"manifest.json").read_text())
    assert manifest["git_commit"]=="test-commit" and manifest["scenario_hash_sha256"]
def test_identical_inputs_reproduce_scientific_outputs():
    scenario=read_scenario(ROOT/"configs/asal/reference_scenario.json")
    a=execute_reference_run(scenario); b=execute_reference_run(scenario)
    assert a.run["outputs"]==b.run["outputs"]
    assert a.manifest["input_hash_sha256"]==b.manifest["input_hash_sha256"]
