import json
import pytest
from pathlib import Path
from gaiagenesis.cli.main import main
ROOT=Path(__file__).resolve().parents[1]
def test_cli_validate(capsys):
    assert main(["validate",str(ROOT/"configs/asal/reference_scenario.json")])==0
    assert "VALID:" in capsys.readouterr().out
def test_cli_run(tmp_path,capsys):
    assert main(["run",str(ROOT/"configs/underwater/reference_scenario.json"),"--output-dir",str(tmp_path)])==0
    assert "COMPLETED:" in capsys.readouterr().out and (tmp_path/"manifest.json").exists()
def test_cli_bounds(tmp_path,capsys):
    scenario=ROOT/"configs/underwater/reference_scenario.json"
    intervals=ROOT/"configs/underwater/analysis/inventory_bounds.example.json"; output=tmp_path/"bounds.json"
    assert main(["bounds",str(scenario),str(intervals),"--output",str(output)])==0
    assert "FEASIBLE FOR ALL BOUNDS: True" in capsys.readouterr().out
    result=json.loads(output.read_text())
    assert result["lower_final_quantity"]==98.665 and result["upper_final_quantity"]==103.365
def test_cli_validate_sources(capsys):
    assert main(["validate-sources",str(ROOT/"data/source_registry.json")])==0
    assert "VALID SOURCE REGISTRY: 0 records" in capsys.readouterr().out
def test_cli_bounds_missing_file_fails_cleanly(tmp_path,capsys):
    scenario=ROOT/"configs/underwater/reference_scenario.json"
    assert main(["bounds",str(scenario),str(tmp_path/"missing.json")])==2
    assert "Unable to read interval bounds JSON" in capsys.readouterr().err
def test_cli_bounds_rejects_extra_keys(tmp_path,capsys):
    scenario=ROOT/"configs/underwater/reference_scenario.json"; intervals=tmp_path/"bounds.json"
    intervals.write_text('{"initial_quantity":{"lower":1,"upper":2},"input_rate":{"lower":1,"upper":2},"output_rate":{"lower":1,"upper":2},"elapsed_time":{"lower":1,"upper":2},"guessed":3}')
    assert main(["bounds",str(scenario),str(intervals)])==2
    assert "must contain exactly" in capsys.readouterr().err
def test_network_cli_writes_conservation_report(tmp_path):
    model=ROOT/"configs/network/two_inventory_transfer.example.json"; output=tmp_path/"network.json"
    assert main(["network",str(model),"--output",str(output)])==0
    result=json.loads(output.read_text())
    assert result["conservation_passed"] is True
    assert result["conservation_by_dimension"]["mass"]["residual_base"]==pytest.approx(0.0)
    assert len(result["model_sha256"])==64
    from gaiagenesis import __version__
    assert result["software_version"]==__version__
def test_reaction_cli_writes_stoichiometric_mass_closure_report(tmp_path):
    model=ROOT/"configs/reactions/water_formation.example.json"; output=tmp_path/"reaction.json"
    assert main(["reaction",str(model),"--output",str(output)])==0
    result=json.loads(output.read_text())
    assert result["mass_closure_passed"] and result["mass_balance_passed"]
    assert result["limiting_reactants"]==["O2"]
    assert result["output_contract"]=="gaiagenesis.reaction-extent-result/1.0"
def test_reaction_cli_returns_nonzero_for_unbalanced_stoichiometry(tmp_path):
    model=json.loads((ROOT/"configs/reactions/water_formation.example.json").read_text())
    model["molar_mass_g_mol"]["H2O"]=19.0; path=tmp_path/"unbalanced.json"; path.write_text(json.dumps(model))
    output=tmp_path/"unbalanced-result.json"
    assert main(["reaction",str(path),"--output",str(output)])==3
    assert json.loads(output.read_text())["mass_balance_passed"] is False
