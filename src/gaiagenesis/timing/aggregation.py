"""Conservative integration of piecewise-constant model flux samples."""
from __future__ import annotations

import math
from typing import Any

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.core.units import rate_factor


def integrate_rate_samples(
    samples: list[dict[str, Any]],
    *,
    start_time_s: float,
    end_time_s: float,
) -> dict[str, Any]:
    """Integrate left-held rate samples without extrapolating beyond coverage.

    Every sample gives the rate valid from its timestamp up to the next
    timestamp. The first and last timestamps must exactly cover the requested
    interval. All rates must use one compatible mass/time unit.
    """
    for value, label in ((start_time_s, "start_time_s"), (end_time_s, "end_time_s")):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ModelInputError(f"{label} must be finite numeric data.")
    start, end = float(start_time_s), float(end_time_s)
    if start < 0 or end <= start:
        raise ModelInputError("Integration window must be non-negative and have positive duration.")
    if not isinstance(samples, list) or len(samples) < 2:
        raise ModelInputError("At least two rate samples are required to integrate an interval.")
    normalized = []
    unit = None
    previous = None
    for index, sample in enumerate(samples):
        if not isinstance(sample, dict) or set(sample) != {"time_s", "rate", "rate_unit"}:
            raise ModelInputError(f"samples[{index}] must contain exactly time_s, rate and rate_unit.")
        timestamp = sample["time_s"]
        rate = sample["rate"]
        if isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)) or not math.isfinite(timestamp):
            raise ModelInputError(f"samples[{index}].time_s must be finite.")
        if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not math.isfinite(rate) or rate < 0:
            raise ModelInputError(f"samples[{index}].rate must be finite and non-negative.")
        if not isinstance(sample["rate_unit"], str):
            raise ModelInputError(f"samples[{index}].rate_unit must be a string.")
        if unit is None:
            unit = sample["rate_unit"]
        elif sample["rate_unit"] != unit:
            raise ModelInputError("All rate samples must use the same rate_unit.")
        if previous is not None and timestamp <= previous:
            raise ModelInputError("Rate sample timestamps must be strictly increasing.")
        previous = float(timestamp)
        normalized.append((float(timestamp), float(rate)))
    if not math.isclose(normalized[0][0], start, rel_tol=0.0, abs_tol=1e-9):
        raise ModelInputError("Rate samples must begin exactly at the integration window start; extrapolation is prohibited.")
    if not math.isclose(normalized[-1][0], end, rel_tol=0.0, abs_tol=1e-9):
        raise ModelInputError("Rate samples must end exactly at the integration window end; extrapolation is prohibited.")
    try:
        scale = rate_factor(unit, "kg")
    except (TypeError, ValueError) as exc:
        raise ModelInputError(f"Unsupported rate sample unit: {exc}") from exc
    total_kg = 0.0
    segments = []
    for (left_time, rate), (right_time, _) in zip(normalized, normalized[1:]):
        duration = right_time - left_time
        amount = rate * scale * duration
        total_kg += amount
        segments.append({
            "start_time_s": left_time,
            "end_time_s": right_time,
            "rate": rate,
            "rate_unit": unit,
            "integrated_mass_kg": amount,
        })
    return {
        "start_time_s": start,
        "end_time_s": end,
        "duration_s": end - start,
        "source_rate_unit": unit,
        "integrated_mass_kg": total_kg,
        "average_rate_kg_per_s": total_kg / (end - start),
        "interpolation": "ZERO_ORDER_HOLD_LEFT_CONTINUOUS",
        "segments": segments,
        "extrapolation": "PROHIBITED",
    }
