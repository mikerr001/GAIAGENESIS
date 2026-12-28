"""Deterministic fixed-step simulation clock (timekeeping only; no solver)."""
from __future__ import annotations
from dataclasses import dataclass
import math
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.timing.units import to_seconds
@dataclass(frozen=True)
class ClockSnapshot:
    tick: int
    elapsed_seconds: float
@dataclass
class SimulationClock:
    """Integer-tick clock avoiding cumulative floating-point time drift."""
    step_seconds: float
    tick: int = 0
    def __post_init__(self) -> None:
        if isinstance(self.step_seconds, bool) or not isinstance(self.step_seconds, (int, float)) or not math.isfinite(self.step_seconds) or self.step_seconds <= 0:
            raise ModelInputError("step_seconds must be finite and greater than zero.")
        if isinstance(self.tick, bool) or not isinstance(self.tick, int) or self.tick < 0:
            raise ModelInputError("tick must be a non-negative integer.")
        self.step_seconds = float(self.step_seconds)
    @classmethod
    def from_step(cls, value: float, unit: str, *, tick: int = 0) -> "SimulationClock":
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ModelInputError("step value must be finite numeric data greater than zero.")
        try: seconds = to_seconds(value, unit)
        except (TypeError, ValueError) as exc: raise ModelInputError(str(exc)) from exc
        return cls(seconds, tick)
    @property
    def elapsed_seconds(self) -> float: return self.tick * self.step_seconds
    def snapshot(self) -> ClockSnapshot: return ClockSnapshot(self.tick, self.elapsed_seconds)
    def advance(self, steps: int = 1) -> ClockSnapshot:
        if isinstance(steps, bool) or not isinstance(steps, int) or steps <= 0: raise ModelInputError("steps must be a positive integer.")
        next_tick = self.tick + steps
        if not math.isfinite(next_tick * self.step_seconds): raise ModelInputError("advance would produce a non-finite elapsed time.")
        self.tick = next_tick
        return self.snapshot()
    def restore(self, snapshot: ClockSnapshot) -> None:
        if not isinstance(snapshot, ClockSnapshot) or isinstance(snapshot.tick, bool) or not isinstance(snapshot.tick, int) or snapshot.tick < 0:
            raise ModelInputError("snapshot must contain a non-negative integer tick.")
        if isinstance(snapshot.elapsed_seconds, bool) or not isinstance(snapshot.elapsed_seconds, (int, float)) or not math.isfinite(snapshot.elapsed_seconds):
            raise ModelInputError("snapshot elapsed_seconds must be finite numeric data.")
        expected = snapshot.tick * self.step_seconds
        if not math.isfinite(expected) or not math.isclose(snapshot.elapsed_seconds, expected, rel_tol=1e-12, abs_tol=1e-12):
            raise ModelInputError("snapshot elapsed_seconds is inconsistent with this clock step.")
        self.tick = snapshot.tick
