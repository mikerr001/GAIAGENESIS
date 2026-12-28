import pytest
from gaiagenesis.coupling.pbr_mapping import pbr02_row_to_state_vector
from gaiagenesis.core.errors import ModelInputError

ROW={"biomass_gDW_L":0.1,"dic_mmolC_L":2.0,"oxygen_mmol_L":0.2,"nitrogen_mmol_L":1.0,"phosphorus_mmol_L":0.1}
QUOTAS={"q_c":35.0,"q_n":8.0,"q_p":0.8}
def test_pbr02_native_units_map_to_elemental_mass_pools():
    state=pbr02_row_to_state_vector(ROW,state_id="map-test",culture_volume_l=1.0,
      liquid_density_kg_m3=997.0,quotas_mmol_gdw=QUOTAS,evidence_class="SYNTHETIC").to_dict()
    pools={p["pool_id"]:p for p in state["pools"]}
    assert pools["DIC_C"]["quantity"]==pytest.approx(2*12.011/1_000_000)
    assert pools["ALGAE_BIOMASS_C"]["quantity"]==pytest.approx(3.5*12.011/1_000_000)
    assert pools["DISSOLVED_N"]["quantity"]==pytest.approx(14.007/1_000_000)
    assert pools["ALGAE_BIOMASS_N"]["quantity"]==pytest.approx(0.8*14.007/1_000_000)
    assert pools["DISSOLVED_P"]["quantity"]==pytest.approx(0.1*30.973761998/1_000_000)
    assert pools["ALGAE_BIOMASS_P"]["quantity"]==pytest.approx(0.08*30.973761998/1_000_000)
    assert pools["DISSOLVED_O2_O"]["quantity"]==pytest.approx(0.2*31.998/1_000_000)
    assert pools["CULTURE_WATER"]["quantity"]==pytest.approx(0.997)
def test_pbr04_headspace_oxygen_maps_to_elemental_oxygen_mass():
    state=pbr02_row_to_state_vector(ROW,state_id="map-headspace",culture_volume_l=1.0,
      liquid_density_kg_m3=997.0,quotas_mmol_gdw=QUOTAS,headspace_oxygen_mmol=0.1).to_dict()
    pool=next(p for p in state["pools"] if p["pool_id"]=="HEADSPACE_O2_O")
    assert pool["resource_id"]=="O"
    assert pool["quantity"]==pytest.approx(0.1*31.998/1_000_000)
def test_pbr_mapping_rejects_missing_native_state_fields():
    with pytest.raises(ModelInputError,match="missing fields"):
        pbr02_row_to_state_vector({"biomass_gDW_L":0.1},state_id="bad",culture_volume_l=1,
          liquid_density_kg_m3=997,quotas_mmol_gdw=QUOTAS)
