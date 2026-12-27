import pytest
from gaiagenesis.coupling.pbr_mapping import habitat_row_to_state_vector
def test_pbr06_native_inventory_maps_to_canonical_elemental_mass():
 row={"oxygen_mmol":1000,"carbon_dioxide_mmol":500,"water_l":100,"nitrogen_mmol":100,"phosphorus_mmol":10}
 state=habitat_row_to_state_vector(row,state_id="habitat-map",liquid_density_kg_m3=997).to_dict()
 p={x["pool_id"]:x for x in state["pools"]}
 assert p["HABITAT_CO2_C"]["quantity"]==pytest.approx(500*12.011/1_000_000)
 assert p["HABITAT_O2_O"]["quantity"]==pytest.approx(1000*31.998/1_000_000)
 assert p["HABITAT_CO2_O"]["quantity"]==pytest.approx(500*31.998/1_000_000)
 assert p["HABITAT_WATER"]["quantity"]==pytest.approx(99.7)
