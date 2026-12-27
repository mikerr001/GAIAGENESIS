from pathlib import Path
from gaiagenesis.cli.main import main
ROOT=Path(__file__).resolve().parents[1]
def test_validate_cli(capsys):
    assert main(["validate",str(ROOT/"configs/underwater/reference_scenario.json")])==0
    assert "VALID:" in capsys.readouterr().out
def test_run_cli_writes_artifacts(tmp_path):
    assert main(["run",str(ROOT/"configs/asal/reference_scenario.json"),"--output-dir",str(tmp_path)])==0
    assert (tmp_path/"run.json").exists() and (tmp_path/"manifest.json").exists() and (tmp_path/"report.txt").exists()
