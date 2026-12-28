import json
from pathlib import Path
import pytest
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.core.network import run_inventory_network
ROOT=Path(__file__).resolve().parents[2]
def example(): return json.loads((ROOT/"configs/network/two_inventory_transfer.example.json").read_text())
def test_internal_and_external_flows_balance_and_conserve():
    result=run_inventory_network(example()); by_id={x["inventory_id"]:x for x in result.inventories}
    assert by_id["STORE-A"]["final_quantity"]==pytest.approx(7.5)
    assert by_id["STORE-B"]["final_quantity"]==pytest.approx(4.75)
    mass=result.conservation_by_dimension["mass"]
    assert mass["external_net_base"]==pytest.approx(0.25) and mass["residual_base"]==pytest.approx(0.0)
    assert result.conservation_passed
def test_unit_conversion_across_inventory_units():
    data=example(); data["inventories"][1]["unit"]="g"; data["inventories"][1]["initial_quantity"]=2000
    result=run_inventory_network(data); item=next(x for x in result.inventories if x["inventory_id"]=="STORE-B")
    assert item["final_quantity"]==pytest.approx(4750) and result.conservation_passed
def test_overdraw_is_rejected_not_clamped():
    data=example(); data["flows"]=[data["flows"][0]]; data["flows"][0]["rate"]=11
    with pytest.raises(ModelInputError,match="overdraws"): run_inventory_network(data)
def test_unknown_endpoint_rejected():
    data=example(); data["flows"][0]["destination_inventory"]="MISSING"
    with pytest.raises(ModelInputError,match="unknown destination"): run_inventory_network(data)
def test_incompatible_flow_dimension_rejected():
    data=example(); data["flows"][0]["rate_unit"]="L/day"
    with pytest.raises(ModelInputError,match="dimension"): run_inventory_network(data)
def test_flow_cannot_have_two_external_endpoints():
    data=example(); data["flows"][0]["source_inventory"]=None; data["flows"][0]["destination_inventory"]=None
    with pytest.raises(ModelInputError,match="both endpoints external"): run_inventory_network(data)
def test_duplicate_flow_ids_rejected():
    data=example(); data["flows"][1]["flow_id"]=data["flows"][0]["flow_id"]
    with pytest.raises(ModelInputError,match="unique"): run_inventory_network(data)
def test_boolean_is_not_numeric_rate():
    data=example(); data["flows"][0]["rate"]=True
    with pytest.raises(ModelInputError,match="finite numeric"): run_inventory_network(data)
def test_conservation_is_accounted_per_physical_dimension():
    data=example()
    data["inventories"].append({"inventory_id":"WATER","initial_quantity":5,"unit":"L","evidence_class":"SYNTHETIC"})
    data["flows"].append({"flow_id":"WATER-INPUT","source_inventory":None,"destination_inventory":"WATER","rate":1,"rate_unit":"L/day","evidence_class":"SYNTHETIC"})
    result=run_inventory_network(data)
    assert set(result.conservation_by_dimension)=={"mass","volume"}
    assert result.conservation_by_dimension["volume"]["external_net_base"]==pytest.approx(0.001)
    assert result.conservation_passed
def test_internal_flow_endpoints_must_have_same_physical_dimension():
    data=example(); data["inventories"].append({"inventory_id":"ENERGY","initial_quantity":5,"unit":"kWh","evidence_class":"SYNTHETIC"})
    data["flows"][0]["destination_inventory"]="ENERGY"
    with pytest.raises(ModelInputError,match="inventory ENERGY requires energy"): run_inventory_network(data)
def test_network_requires_positive_duration():
    data=example(); data["duration"]=0
    with pytest.raises(ModelInputError,match="greater than zero"): run_inventory_network(data)
def test_endpoint_must_be_string_or_null():
    data=example(); data["flows"][0]["source_inventory"]=["STORE-A"]
    with pytest.raises(ModelInputError,match="known ID or null"): run_inventory_network(data)
def _source_registry():
    return {"registry_version":"1.0","records":[{"source_id":"SOURCE-001","title":"Test source","creator":"Test author",
      "publisher":"Test publisher","source_type":"TECHNICAL_REPORT","publication_date":None,"retrieved_date":"2026-12-22",
      "url":"https://example.org/source","doi":None,"version":"1","license_status":"UNKNOWN","license_name":None,
      "checksum_sha256":None,"applicability_domain":"Unit test only","limitations":["Synthetic test record; not a real source."],"notes":[]}]}
def test_measured_flow_requires_source_id():
    data=example(); data["flows"][0]["evidence_class"]="MEASURED_EXTERNAL"
    with pytest.raises(ModelInputError,match="requires source_id"): run_inventory_network(data)
def test_unknown_flow_source_id_rejected():
    data=example(); data["flows"][0].update({"evidence_class":"LITERATURE_SUPPORTED","source_id":"NOT-REGISTERED"})
    with pytest.raises(ModelInputError,match="unknown source_id"): run_inventory_network(data,source_registry=_source_registry())
def test_registered_flow_source_id_is_preserved_in_result():
    data=example(); data["flows"][0].update({"evidence_class":"LITERATURE_SUPPORTED","source_id":"SOURCE-001"})
    result=run_inventory_network(data,source_registry=_source_registry())
    assert result.flows[0]["source_id"]=="SOURCE-001" and result.flows[0]["evidence_class"]=="LITERATURE_SUPPORTED"
def test_source_id_requires_registry_for_resolution():
    data=example(); data["inventories"][0]["source_id"]="SOURCE-001"
    with pytest.raises(ModelInputError,match="no source_registry"): run_inventory_network(data)
