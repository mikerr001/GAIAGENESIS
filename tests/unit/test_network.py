from gaiagenesis.coupling.network import run_inventory_network

def test_internal_transfer_conserves_total_inventory():
    result=run_inventory_network({"model_id":"transfer","duration":2,"time_unit":"h",
      "inventories":[{"inventory_id":"a","initial_quantity":10,"unit":"L","evidence_class":"SYNTHETIC"},
                     {"inventory_id":"b","initial_quantity":0,"unit":"L","evidence_class":"SYNTHETIC"}],
      "flows":[{"flow_id":"a-to-b","source_inventory":"a","destination_inventory":"b","rate":2,"rate_unit":"L/h","evidence_class":"SYNTHETIC"}]})
    assert result.conservation_passed
    assert [x["final_quantity"] for x in result.inventories]==[6,4]

def test_external_input_is_included_in_conservation_accounting():
    result=run_inventory_network({"model_id":"external","duration":1,"time_unit":"h",
      "inventories":[{"inventory_id":"water","initial_quantity":1,"unit":"L","evidence_class":"SYNTHETIC"}],
      "flows":[{"flow_id":"in","source_inventory":None,"destination_inventory":"water","rate":0.5,"rate_unit":"L/h","evidence_class":"SYNTHETIC"}]})
    assert result.conservation_passed
    assert result.inventories[0]["final_quantity"]==1.5
