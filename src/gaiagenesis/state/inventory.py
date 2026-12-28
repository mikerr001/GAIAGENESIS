"""Transparent analytical inventory balance; intentionally non-biological."""
from __future__ import annotations
from dataclasses import asdict, dataclass
import math
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.core.units import inventory_factor, rate_factor, time_factor
@dataclass(frozen=True)
class InventoryInput:
    inventory_id: str
    initial_quantity: float
    inventory_unit: str
    input_rate: float
    output_rate: float
    rate_unit: str
    elapsed_time: float
    time_unit: str
    evidence_class: str = "SYNTHETIC"
@dataclass(frozen=True)
class InventoryResult:
    inventory_id: str
    initial_quantity: float
    input_quantity: float
    output_quantity: float
    net_change: float
    final_quantity: float
    inventory_unit: str
    elapsed_time: float
    time_unit: str
    evidence_class: str
    status: str = "COMPLETED"
    def to_dict(self) -> dict: return asdict(self)
def calculate_inventory_balance(data: InventoryInput) -> InventoryResult:
    """Calculate Qf = Q0 + (input_rate - output_rate) * elapsed_time."""
    values = (data.initial_quantity, data.input_rate, data.output_rate, data.elapsed_time)
    if not all(math.isfinite(v) for v in values): raise ModelInputError("All numeric inputs must be finite.")
    if not data.inventory_id.strip(): raise ModelInputError("inventory_id must not be blank.")
    if data.initial_quantity < 0 or data.input_rate < 0 or data.output_rate < 0: raise ModelInputError("Initial quantity and external rates must be non-negative.")
    if data.elapsed_time <= 0: raise ModelInputError("elapsed_time must be greater than zero.")
    try:
        inventory_factor(data.inventory_unit)
        rate_per_second = rate_factor(data.rate_unit, data.inventory_unit)
        duration_seconds = data.elapsed_time * time_factor(data.time_unit)
    except ValueError as exc: raise ModelInputError(str(exc)) from exc
    in_qty = data.input_rate * rate_per_second * duration_seconds
    out_qty = data.output_rate * rate_per_second * duration_seconds
    net = in_qty - out_qty
    final = data.initial_quantity + net
    tolerance = max(1e-12, abs(data.initial_quantity) * 1e-12)
    if final < -tolerance:
        raise ModelInputError(f"Balance produces negative inventory ({final:.12g} {data.inventory_unit}); the requested withdrawal exceeds available inventory.")
    if final < 0: final = 0.0
    return InventoryResult(data.inventory_id, data.initial_quantity, in_qty, out_qty, net, final,
                           data.inventory_unit, data.elapsed_time, data.time_unit, data.evidence_class)
