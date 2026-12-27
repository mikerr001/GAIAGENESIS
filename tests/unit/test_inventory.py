import pytest
from gaiagenesis.state.inventory import InventoryInput, calculate_inventory_balance
from gaiagenesis.core.errors import ModelInputError

def test_inventory_balance_converts_units_and_conserves_balance():
    result=calculate_inventory_balance(InventoryInput("water",10,"L",2,0.5,"L/h",2,"h"))
    assert result.input_quantity==pytest.approx(4)
    assert result.output_quantity==pytest.approx(1)
    assert result.final_quantity==pytest.approx(13)

def test_inventory_balance_fails_closed_on_overdraw():
    with pytest.raises(ModelInputError):
        calculate_inventory_balance(InventoryInput("water",1,"L",0,2,"L/h",1,"h"))
