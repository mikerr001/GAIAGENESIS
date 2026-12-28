import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.timing.aggregation import integrate_rate_samples


def test_piecewise_constant_flux_samples_integrate_without_changing_units():
    result = integrate_rate_samples(
        [
            {"time_s": 0, "rate": 0.1, "rate_unit": "kg/day"},
            {"time_s": 43200, "rate": 0.2, "rate_unit": "kg/day"},
            {"time_s": 86400, "rate": 0.2, "rate_unit": "kg/day"},
        ],
        start_time_s=0,
        end_time_s=86400,
    )
    assert result["integrated_mass_kg"] == pytest.approx(0.15)
    assert result["average_rate_kg_per_s"] == pytest.approx(0.15 / 86400)
    assert result["interpolation"] == "ZERO_ORDER_HOLD_LEFT_CONTINUOUS"
    assert result["extrapolation"] == "PROHIBITED"


def test_flux_integration_rejects_uncovered_window_and_extrapolation():
    samples = [
        {"time_s": 10, "rate": 1, "rate_unit": "kg/s"},
        {"time_s": 100, "rate": 1, "rate_unit": "kg/s"},
    ]
    with pytest.raises(ModelInputError, match="begin exactly"):
        integrate_rate_samples(samples, start_time_s=0, end_time_s=100)
    with pytest.raises(ModelInputError, match="end exactly"):
        integrate_rate_samples(samples, start_time_s=10, end_time_s=120)


def test_flux_integration_rejects_duplicate_times_and_mixed_units():
    duplicate = [
        {"time_s": 0, "rate": 1, "rate_unit": "kg/s"},
        {"time_s": 0, "rate": 1, "rate_unit": "kg/s"},
    ]
    with pytest.raises(ModelInputError, match="strictly increasing"):
        integrate_rate_samples(duplicate, start_time_s=0, end_time_s=1)
    mixed = [
        {"time_s": 0, "rate": 1, "rate_unit": "kg/s"},
        {"time_s": 1, "rate": 1, "rate_unit": "g/s"},
    ]
    with pytest.raises(ModelInputError, match="same rate_unit"):
        integrate_rate_samples(mixed, start_time_s=0, end_time_s=1)


def test_flux_integration_rejects_negative_and_non_finite_rates():
    invalid = [
        {"time_s": 0, "rate": -1, "rate_unit": "kg/s"},
        {"time_s": 1, "rate": 1, "rate_unit": "kg/s"},
    ]
    with pytest.raises(ModelInputError, match="non-negative"):
        integrate_rate_samples(invalid, start_time_s=0, end_time_s=1)
