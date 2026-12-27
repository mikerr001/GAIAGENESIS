"""Deterministic multi-rate event planning on integer base-clock ticks."""
from __future__ import annotations
from dataclasses import dataclass
import math
from gaiagenesis.core.errors import ModelInputError
@dataclass(frozen=True)
class ScheduledStep:
    partition: str
    macro_index: int
    start_tick: int
    end_tick: int
@dataclass(frozen=True)
class MultiRatePlan:
    """Schedule skeleton; it does not execute model solvers."""
    base_tick_seconds: float
    partitions: tuple[tuple[str, int], ...]
    macro_step_ticks: int
    @classmethod
    def create(cls, base_tick_seconds: float, partition_steps: dict[str, int]) -> "MultiRatePlan":
        if isinstance(base_tick_seconds, bool) or not isinstance(base_tick_seconds, (int, float)) or not math.isfinite(base_tick_seconds) or base_tick_seconds <= 0:
            raise ModelInputError("base_tick_seconds must be finite and greater than zero.")
        if not isinstance(partition_steps, dict) or not partition_steps: raise ModelInputError("partition_steps must be a non-empty mapping.")
        normalized = []
        for name, ticks in partition_steps.items():
            if not isinstance(name, str) or not name.strip(): raise ModelInputError("Partition names must be non-empty strings.")
            if isinstance(ticks, bool) or not isinstance(ticks, int) or ticks <= 0: raise ModelInputError(f"Partition {name!r} step_ticks must be a positive integer.")
            normalized.append((name, ticks))
        return cls(float(base_tick_seconds), tuple(normalized), math.lcm(*(ticks for _, ticks in normalized)))
    @property
    def macro_step_seconds(self) -> float: return self.macro_step_ticks * self.base_tick_seconds
    @property
    def partition_step_seconds(self) -> dict[str, float]:
        return {name: ticks * self.base_tick_seconds for name, ticks in self.partitions}
    def _validate_window(self, macro_steps: int, start_tick: int) -> None:
        if isinstance(macro_steps, bool) or not isinstance(macro_steps, int) or macro_steps <= 0: raise ModelInputError("macro_steps must be a positive integer.")
        if isinstance(start_tick, bool) or not isinstance(start_tick, int) or start_tick < 0: raise ModelInputError("start_tick must be a non-negative integer.")
    def barrier_ticks(self, macro_steps: int = 1, *, start_tick: int = 0) -> tuple[int, ...]:
        self._validate_window(macro_steps, start_tick)
        return tuple(start_tick + i * self.macro_step_ticks for i in range(1, macro_steps + 1))
    def schedule(self, macro_steps: int = 1, *, start_tick: int = 0) -> tuple[ScheduledStep, ...]:
        self._validate_window(macro_steps, start_tick)
        events = []
        for macro_index in range(macro_steps):
            macro_start = start_tick + macro_index * self.macro_step_ticks
            macro_end = macro_start + self.macro_step_ticks
            for name, step_ticks in self.partitions:
                end_tick = macro_start + step_ticks
                while end_tick <= macro_end:
                    events.append(ScheduledStep(name, macro_index, end_tick-step_ticks, end_tick))
                    end_tick += step_ticks
        return tuple(sorted(events, key=lambda event: (event.end_tick, event.partition)))
