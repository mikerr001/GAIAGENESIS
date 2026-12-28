from __future__ import annotations

import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.verification.parameter_fit import fit_bounded_least_squares


def test_bounded_least_squares_recovers_linear_parameters():
    x = [0.0, 1.0, 2.0, 3.0]
    observed = [3.0, 5.0, 7.0, 9.0]

    def predict(parameters):
        return [parameters["slope"] * value + parameters["intercept"] for value in x]

    result = fit_bounded_least_squares(
        observed,
        predict,
        [
            {"parameter_id": "slope", "initial": 1.0, "lower": 0.0, "upper": 4.0},
            {"parameter_id": "intercept", "initial": 1.0, "lower": 0.0, "upper": 4.0},
        ],
    )
    assert result["fit_status"] == "CONVERGED"
    assert result["parameters"]["slope"] == pytest.approx(2.0, abs=1e-5)
    assert result["parameters"]["intercept"] == pytest.approx(3.0, abs=1e-5)
    assert result["metrics"]["rmse"] < 1e-6
    assert result["identifiability"]["locally_full_column_rank"] is True


def test_bounded_least_squares_reports_local_rank_deficiency():
    observed = [2.0, 2.0, 2.0]

    def predict(parameters):
        value = parameters["first"] + parameters["second"]
        return [value, value, value]

    result = fit_bounded_least_squares(
        observed,
        predict,
        [
            {"parameter_id": "first", "initial": 0.5, "lower": 0.0, "upper": 2.0},
            {"parameter_id": "second", "initial": 0.5, "lower": 0.0, "upper": 2.0},
        ],
    )
    assert result["identifiability"]["local_jacobian_rank"] == 1
    assert result["identifiability"]["locally_full_column_rank"] is False


def test_bounded_least_squares_rejects_initial_value_outside_bounds():
    with pytest.raises(ModelInputError, match="initial within bounds"):
        fit_bounded_least_squares(
            [1.0, 2.0],
            lambda parameters: [0.0, 0.0],
            [{"parameter_id": "rate", "initial": 3.0, "lower": 0.0, "upper": 2.0}],
        )
