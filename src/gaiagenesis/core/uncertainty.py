"""Worst-case interval propagation; not a probability distribution or confidence interval."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from itertools import product
import math
from .errors import ModelInputError
from .units import inventory_factor, rate_factor, time_factor
@dataclass(frozen=True)
class Interval:
    lower: float
    upper: float
    def validate(self, name: str, *, strictly_positive: bool = False) -> None:
        if any(isinstance(v,bool) or not isinstance(v,(int,float)) for v in (self.lower,self.upper)): raise ModelInputError(f"{name} interval bounds must be numeric.")
        if not math.isfinite(self.lower) or not math.isfinite(self.upper): raise ModelInputError(f"{name} interval bounds must be finite.")
        if self.lower>self.upper: raise ModelInputError(f"{name} interval lower bound exceeds upper bound.")
        if self.lower<0 or (strictly_positive and self.lower<=0): raise ModelInputError(f"{name} interval must be {'positive' if strictly_positive else 'non-negative'}.")
@dataclass(frozen=True)
class InventoryUncertaintyInput:
    initial_quantity: Interval
    input_rate: Interval
    output_rate: Interval
    rate_unit: str
    elapsed_time: Interval
    time_unit: str
    inventory_unit: str
@dataclass(frozen=True)
class InventoryUncertaintyResult:
    lower_final_quantity: float
    upper_final_quantity: float
    inventory_unit: str
    feasible_for_all_bounds: bool
    interpretation: str = "WORST_CASE_INTERVAL_NOT_PROBABILISTIC"
    def to_dict(self) -> dict: return asdict(self)
def propagate_inventory_interval(data: InventoryUncertaintyInput) -> InventoryUncertaintyResult:
    data.initial_quantity.validate("initial_quantity"); data.input_rate.validate("input_rate")
    data.output_rate.validate("output_rate"); data.elapsed_time.validate("elapsed_time",strictly_positive=True)
    try:
        inventory_factor(data.inventory_unit); rate_scale=rate_factor(data.rate_unit,data.inventory_unit); duration_scale=time_factor(data.time_unit)
    except ValueError as exc: raise ModelInputError(str(exc)) from exc
    values=[q+(rin-rout)*rate_scale*duration*duration_scale for q,rin,rout,duration in product(
        (data.initial_quantity.lower,data.initial_quantity.upper),(data.input_rate.lower,data.input_rate.upper),
        (data.output_rate.lower,data.output_rate.upper),(data.elapsed_time.lower,data.elapsed_time.upper))]
    lo,hi=min(values),max(values)
    return InventoryUncertaintyResult(lo,hi,data.inventory_unit,lo>=0)
