import json
from pathlib import Path
from jsonschema import Draft202012Validator
import pytest
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.coupling.balance import run_coupled_balance
ROOT=Path(__file__).resolve().parents[2]
def fixture(): return json.loads((ROOT/"configs/coupled/algae_crop_synthetic.json").read_text())
def test_canonical_resource_vector_balances_c_n_p_and_water():
    result=run_coupled_balance(fixture()).to_dict()
    assert set(result["resource_balances"])=={"C","N","P","O","H2O"} and result["conservation_passed"]
    assert all(abs(v["residual_kg"])<1e-10 for v in result["resource_balances"].values())
    assert result["interpretation"].endswith("NOT_BIOLOGICAL_KINETICS")
def test_algae_to_crop_resource_transfers_are_explicit():
    result=run_coupled_balance(fixture()).to_dict(); pools={p["pool_id"]:p for p in result["final_state"]["pools"]}
    assert pools["DIC_C"]["quantity"]==pytest.approx(0.9)
    assert pools["ALGAE_C"]["quantity"]==pytest.approx(0.59)
    assert pools["CROP_C"]["quantity"]==pytest.approx(0.31)
def test_external_resource_inputs_and_outputs_are_explicit():
    data=fixture(); data["fluxes"].extend([
      {"flux_id":"C-EXTERNAL-INPUT","resource_id":"C","source_pool":None,"destination_pool":"DIC_C","rate":0.2,"rate_unit":"kg/day","evidence_class":"SYNTHETIC"},
      {"flux_id":"C-EXTERNAL-OUTPUT","resource_id":"C","source_pool":"ALGAE_C","destination_pool":None,"rate":0.05,"rate_unit":"kg/day","evidence_class":"SYNTHETIC"}])
    result=run_coupled_balance(data); assert result.resource_balances["C"]["external_net_kg"]==pytest.approx(0.15) and result.conservation_passed
def test_cross_resource_transfer_is_rejected():
    data=fixture(); data["fluxes"][0]["resource_id"]="N"
    with pytest.raises(ModelInputError,match="does not match pool"): run_coupled_balance(data)
def test_unknown_pool_is_rejected():
    data=fixture(); data["fluxes"][0]["destination_pool"]="missing"
    with pytest.raises(ModelInputError,match="unknown destination_pool"): run_coupled_balance(data)
def test_resource_flux_cannot_have_two_external_endpoints():
    data=fixture(); data["fluxes"][0]["source_pool"]=None; data["fluxes"][0]["destination_pool"]=None
    with pytest.raises(ModelInputError,match="both endpoints external"): run_coupled_balance(data)
def test_pool_overdraw_fails_closed():
    data=fixture(); data["fluxes"][0]["rate"]=2.0
    with pytest.raises(ModelInputError,match="overdraw pool DIC_C"): run_coupled_balance(data)
def test_elemental_pools_reject_volume_units_without_density_conversion():
    data=fixture(); data["state"]["pools"][0]["unit"]="L"
    with pytest.raises(ModelInputError,match="mass unit"): run_coupled_balance(data)
def test_state_vector_requires_unique_pool_ids():
    data=fixture(); data["state"]["pools"].append(dict(data["state"]["pools"][0]))
    with pytest.raises(ModelInputError,match="unique"): run_coupled_balance(data)
def test_measured_flux_requires_source_registry():
    data=fixture(); data["fluxes"][0]["evidence_class"]="MEASURED_PROJECT"
    with pytest.raises(ModelInputError,match="requires source_id"): run_coupled_balance(data)
def test_coupled_fixture_conforms_to_published_schema():
    schema=json.loads((ROOT/"schemas/coupled-balance-input.schema.json").read_text())
    Draft202012Validator.check_schema(schema); assert Draft202012Validator(schema).is_valid(fixture())
def test_packaged_and_repository_coupled_schemas_match():
    root=ROOT/"schemas/coupled-balance-input.schema.json"; package=ROOT/"src/gaiagenesis/schemas/coupled-balance-input.schema.json"
    assert root.read_bytes()==package.read_bytes()
