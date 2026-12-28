"""Canonical time-unit conversion API."""
from gaiagenesis.core.units import time_factor
SUPPORTED_TIME_UNITS = ("s", "min", "h", "day")
def to_seconds(value: float, unit: str) -> float: return float(value) * time_factor(unit)
__all__ = ["SUPPORTED_TIME_UNITS", "time_factor", "to_seconds"]
