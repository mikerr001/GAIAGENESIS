import pytest
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.core.uncertainty import Interval,InventoryUncertaintyInput,propagate_inventory_interval
def sample(**changes):
    values=dict(initial_quantity=Interval(9,11),input_rate=Interval(1,2),output_rate=Interval(0.5,1),
      rate_unit="L/day",elapsed_time=Interval(2,3),time_unit="day",inventory_unit="L")
    values.update(changes); return InventoryUncertaintyInput(**values)
def test_interval_bounds_include_all_corner_cases():
    result=propagate_inventory_interval(sample())
    assert result.lower_final_quantity==pytest.approx(9)
    assert result.upper_final_quantity==pytest.approx(15.5)
    assert result.feasible_for_all_bounds and result.interpretation=="WORST_CASE_INTERVAL_NOT_PROBABILISTIC"
def test_interval_preserves_negative_bound_and_flags_feasibility():
    result=propagate_inventory_interval(sample(initial_quantity=Interval(1,2),input_rate=Interval(0,0),output_rate=Interval(1,2),elapsed_time=Interval(2,3)))
    assert result.lower_final_quantity==pytest.approx(-5) and result.upper_final_quantity==pytest.approx(0)
    assert not result.feasible_for_all_bounds
def test_unit_conversion_is_applied():
    result=propagate_inventory_interval(sample(initial_quantity=Interval(1000,1000),input_rate=Interval(1,1),output_rate=Interval(0,0),rate_unit="kg/day",inventory_unit="g",elapsed_time=Interval(12,12),time_unit="h"))
    assert result.lower_final_quantity==pytest.approx(1500) and result.upper_final_quantity==pytest.approx(1500)
@pytest.mark.parametrize("interval",[Interval(-1,2),Interval(3,2),Interval(float("nan"),2)])
def test_invalid_interval_rejected(interval):
    with pytest.raises(ModelInputError): propagate_inventory_interval(sample(initial_quantity=interval))
def test_zero_duration_rejected():
    with pytest.raises(ModelInputError,match="positive"): propagate_inventory_interval(sample(elapsed_time=Interval(0,2)))
def test_incompatible_units_rejected():
    with pytest.raises(ModelInputError,match="incompatible"): propagate_inventory_interval(sample(rate_unit="kg/day"))
def test_boolean_bound_rejected_as_non_numeric():
    with pytest.raises(ModelInputError,match="numeric"): propagate_inventory_interval(sample(initial_quantity=Interval(True,2)))
