import math
import pytest
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.core.inventory import InventoryInput,calculate_inventory_balance
def make(**overrides):
    data=dict(inventory_id="water",initial_quantity=10.0,inventory_unit="L",input_rate=2.0,output_rate=1.0,rate_unit="L/day",elapsed_time=3.0,time_unit="day")
    data.update(overrides); return InventoryInput(**data)
def test_net_accumulation():
    result=calculate_inventory_balance(make()); assert result.final_quantity==pytest.approx(13.0); assert result.net_change==pytest.approx(3.0)
def test_zero_net_flux():
    result=calculate_inventory_balance(make(input_rate=1.0,output_rate=1.0)); assert result.final_quantity==pytest.approx(10.0)
def test_net_depletion_without_crossing_zero():
    result=calculate_inventory_balance(make(input_rate=0.0,output_rate=2.0,elapsed_time=4.0)); assert result.final_quantity==pytest.approx(2.0)
def test_unit_conversion_and_time_conversion():
    result=calculate_inventory_balance(make(initial_quantity=1000,inventory_unit="g",input_rate=1,output_rate=0,rate_unit="kg/day",elapsed_time=12,time_unit="h"))
    assert result.final_quantity==pytest.approx(1500.0)
def test_negative_inventory_is_rejected_not_clamped():
    with pytest.raises(ModelInputError,match="negative inventory"): calculate_inventory_balance(make(initial_quantity=1,input_rate=0,output_rate=2,elapsed_time=1))
@pytest.mark.parametrize("field,value",[("initial_quantity",-1),("input_rate",-1),("output_rate",-1),("elapsed_time",0),("elapsed_time",-1)])
def test_invalid_domain_is_rejected(field,value):
    with pytest.raises(ModelInputError): calculate_inventory_balance(make(**{field:value}))
def test_non_finite_input_is_rejected():
    with pytest.raises(ModelInputError,match="finite"): calculate_inventory_balance(make(initial_quantity=math.inf))
def test_dimensionally_incompatible_rate_is_rejected():
    with pytest.raises(ModelInputError,match="incompatible"): calculate_inventory_balance(make(rate_unit="kg/day"))
def test_unknown_units_are_rejected():
    with pytest.raises(ModelInputError,match="Unsupported"): calculate_inventory_balance(make(inventory_unit="widgets"))
