import json
from pathlib import Path
from gaiagenesis.cli.main import main

def test_coupled_balance_cli_writes_elemental_audit(tmp_path):
    root=Path(__file__).resolve().parents[1]
    model=root/"configs/coupled/algae_crop_synthetic.json"; output=tmp_path/"coupled.json"
    assert main(["couple",str(model),"--output",str(output)])==0
    result=json.loads(output.read_text())
    assert result["conservation_passed"] is True
    assert set(result["resource_balances"])=={"C","N","P","H2O"}
    assert result["output_contract"]=="gaiagenesis.coupled-resource-balance/1.0"
