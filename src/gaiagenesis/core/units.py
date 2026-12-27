"""Explicit unit registry for generic inventory accounting."""
from __future__ import annotations
import re
_BASE = {
    "kg": ("mass", 1.0), "g": ("mass", 1e-3), "mg": ("mass", 1e-6),
    "L": ("volume", 1e-3), "mL": ("volume", 1e-6), "m3": ("volume", 1.0),
    "mol": ("amount", 1.0), "mmol": ("amount", 1e-3),
    "J": ("energy", 1.0), "kJ": ("energy", 1e3), "Wh": ("energy", 3600.0), "kWh": ("energy", 3.6e6),
}
_TIME = {"s": 1.0, "min": 60.0, "h": 3600.0, "day": 86400.0}
_RATE_RE = re.compile(r"^([A-Za-z0-9]+)/(s|min|h|day)$")
def inventory_factor(unit: str) -> tuple[str, float]:
    try: return _BASE[unit]
    except KeyError as exc: raise ValueError(f"Unsupported inventory unit: {unit!r}") from exc
def rate_factor(unit: str, inventory_unit: str) -> float:
    match = _RATE_RE.fullmatch(unit)
    if not match: raise ValueError(f"Rate unit must have form '<inventory-unit>/<time-unit>': {unit!r}")
    numerator, time_unit = match.groups()
    inv_dim, inv_factor = inventory_factor(inventory_unit)
    rate_dim, rate_base_factor = inventory_factor(numerator)
    if inv_dim != rate_dim: raise ValueError(f"Rate numerator {numerator!r} is dimensionally incompatible with {inventory_unit!r}")
    return rate_base_factor / inv_factor / _TIME[time_unit]
def time_factor(unit: str) -> float:
    try: return _TIME[unit]
    except KeyError as exc: raise ValueError(f"Unsupported time unit: {unit!r}") from exc
