import pytest
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.coupling.balance import run_coupled_balance

def model():
    pools=[]
    for resource,items in {
      "C":[("DIC_C",1.0),("ALGAE_C",0.5)],
      "N":[("NUTRIENT_N",0.1),("ALGAE_N",0.02)],
      "P":[("PHOSPHATE_P",0.01),("ALGAE_P",0.003)],
      "H2O":[("RESERVOIR_WATER",100.0),("ALGAE_WATER",10.0)]
    }.items():
        pools.extend({"pool_id":name,"resource_id":resource,"quantity":q,"unit":"kg","evidence_class":"SYNTHETIC"} for name,q in items)
    fluxes=[
      {"flux_id":"C-FIXATION-PLACEHOLDER","resource_id":"C","source_pool":"DIC_C","destination_pool":"ALGAE_C","rate":0.1,"rate_unit":"kg/day","evidence_class":"SYNTHETIC","process_id":"algae-loop"},
      {"flux_id":"N-TRANSFER-PLACEHOLDER","resource_id":"N","source_pool":"NUTRIENT_N","destination_pool":"ALGAE_N","rate":0.01,"rate_unit":"kg/day","evidence_class":"SYNTHETIC","process_id":"algae-loop"},
      {"flux_id":"P-TRANSFER-PLACEHOLDER","resource_id":"P","source_pool":"PHOSPHATE_P","destination_pool":"ALGAE_P","rate":0.001,"rate_unit":"kg/day","evidence_class":"SYNTHETIC","process_id":"algae-loop"},
      {"flux_id":"WATER-TRANSFER-PLACEHOLDER","resource_id":"H2O","source_pool":"RESERVOIR_WATER","destination_pool":"ALGAE_WATER","rate":5.0,"rate_unit":"kg/day","evidence_class":"SYNTHETIC","process_id":"hydraulic-loop"}
    ]
    return {"model_id":"SYNTHETIC-COUPLED-RESOURCE-ACCOUNTING","duration":1,"time_unit":"day",
      "state":{"state_id":"SYNTHETIC-ALGAE-CROP-STATE","state_version":"1.0","pools":pools},"fluxes":fluxes}

def test_canonical_resource_vector_balances_c_n_p_and_water():
    result=run_coupled_balance(model()).to_dict()
    assert set(result["resource_balances"])=={"C","N","P","H2O"}
    assert result["conservation_passed"]
    assert all(abs(v["residual_kg"])<1e-10 for v in result["resource_balances"].values())
    assert result["interpretation"].endswith("NOT_BIOLOGICAL_KINETICS")

def test_flux_direction_is_positive_source_to_destination():
    result=run_coupled_balance(model()).to_dict()
    by_id={p["pool_id"]:p for p in result["final_state"]["pools"]}
    assert by_id["DIC_C"]["quantity"]==pytest.approx(0.9)
    assert by_id["ALGAE_C"]["quantity"]==pytest.approx(0.6)

def test_external_resource_inputs_and_outputs_are_explicit():
    data=model()
    data["fluxes"].extend([
      {"flux_id":"C-EXTERNAL-INPUT","resource_id":"C","source_pool":None,"destination_pool":"DIC_C","rate":0.2,"rate_unit":"kg/day","evidence_class":"SYNTHETIC"},
      {"flux_id":"C-EXTERNAL-OUTPUT","resource_id":"C","source_pool":"ALGAE_C","destination_pool":None,"rate":0.05,"rate_unit":"kg/day","evidence_class":"SYNTHETIC"}
    ])
    result=run_coupled_balance(data)
    assert result.resource_balances["C"]["external_net_kg"]==pytest.approx(0.15)
    assert result.conservation_passed

def test_cross_resource_transfer_is_rejected():
    data=model(); data["fluxes"][0]["resource_id"]="N"
    with pytest.raises(ModelInputError,match="does not match pool"): run_coupled_balance(data)

def test_unknown_pool_is_rejected():
    data=model(); data["fluxes"][0]["destination_pool"]="missing"
    with pytest.raises(ModelInputError,match="unknown destination_pool"): run_coupled_balance(data)

def test_resource_flux_cannot_have_two_external_endpoints():
    data=model(); data["fluxes"][0]["source_pool"]=None; data["fluxes"][0]["destination_pool"]=None
    with pytest.raises(ModelInputError,match="both endpoints external"): run_coupled_balance(data)

def test_pool_overdraw_fails_closed():
    data=model(); data["fluxes"][0]["rate"]=2.0
    with pytest.raises(ModelInputError,match="overdraw pool DIC_C"): run_coupled_balance(data)

def test_elemental_pools_reject_volume_units_without_density_conversion():
    data=model(); data["state"]["pools"][0]["unit"]="L"
    with pytest.raises(ModelInputError,match="mass unit"): run_coupled_balance(data)

def test_state_vector_requires_unique_pool_ids():
    data=model(); data["state"]["pools"].append(dict(data["state"]["pools"][0]))
    with pytest.raises(ModelInputError,match="unique"): run_coupled_balance(data)

def test_measured_flux_requires_source_registry():
    data=model(); data["fluxes"][0]["evidence_class"]="MEASURED_PROJECT"
    with pytest.raises(ModelInputError,match="requires source_id"): run_coupled_balance(data)
