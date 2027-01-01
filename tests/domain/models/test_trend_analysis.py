
import math

import pytest

from trading_lab.domain.models.trend_analysis import (
    TrendAnalysis,
    TrendDirection,
    TrendStrength,
)


@pytest.fixture
def valid_trend_data():
    return {
        "direction": TrendDirection.BULLISH,
        "strength": TrendStrength.STRONG,
        "adx_value": 35.5,
        "bullish_score": 4,
        "bearish_score": 2,
    }


def test_trend_analysis_creation(valid_trend_data):
    analysis = TrendAnalysis(**valid_trend_data)

    assert analysis.direction == TrendDirection.BULLISH
    assert analysis.strength == TrendStrength.STRONG
    assert analysis.adx_value == 35.5
    assert analysis.bullish_score == 4
    assert analysis.bearish_score == 2


@pytest.mark.parametrize("direction", list(TrendDirection))
def test_trend_analysis_accepts_all_directions(valid_trend_data, direction):
    valid_trend_data["direction"] = direction

    analysis = TrendAnalysis(**valid_trend_data)

    assert analysis.direction == direction


@pytest.mark.parametrize("strength", list(TrendStrength))
def test_trend_analysis_accepts_all_strengths(valid_trend_data, strength):
    valid_trend_data["strength"] = strength

    analysis = TrendAnalysis(**valid_trend_data)

    assert analysis.strength == strength


@pytest.mark.parametrize(
    "value",
    ["BULLISH", None, 1],
)
def test_direction_rejects_invalid_types(valid_trend_data, value):
    valid_trend_data["direction"] = value

    with pytest.raises(TypeError):
        TrendAnalysis(**valid_trend_data)


@pytest.mark.parametrize(
    "value",
    ["STRONG", None, 1],
)
def test_strength_rejects_invalid_types(valid_trend_data, value):
    valid_trend_data["strength"] = value

    with pytest.raises(TypeError):
        TrendAnalysis(**valid_trend_data)


@pytest.mark.parametrize(
    "value",
    [None, "35.5", True, False],
)
def test_adx_rejects_invalid_types(valid_trend_data, value):
    valid_trend_data["adx_value"] = value

    with pytest.raises(TypeError):
        TrendAnalysis(**valid_trend_data)


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_adx_rejects_non_finite_values(valid_trend_data, value):
    valid_trend_data["adx_value"] = value

    with pytest.raises(ValueError):
        TrendAnalysis(**valid_trend_data)


@pytest.mark.parametrize(
    "value",
    [-0.01, 100.01],
)
def test_adx_rejects_values_outside_range(valid_trend_data, value):
    valid_trend_data["adx_value"] = value

    with pytest.raises(ValueError):
        TrendAnalysis(**valid_trend_data)


@pytest.mark.parametrize("value", [0, 100])
def test_adx_accepts_boundary_values(valid_trend_data, value):
    valid_trend_data["adx_value"] = value

    analysis = TrendAnalysis(**valid_trend_data)

    assert analysis.adx_value == value


@pytest.mark.parametrize(
    "field",
    ["bullish_score", "bearish_score"],
)
@pytest.mark.parametrize(
    "value",
    [None, 1.5, "5", True, False],
)
def test_scores_reject_invalid_types(valid_trend_data, field, value):
    valid_trend_data[field] = value

    with pytest.raises(TypeError):
        TrendAnalysis(**valid_trend_data)


@pytest.mark.parametrize(
    "field",
    ["bullish_score", "bearish_score"],
)
def test_scores_reject_negative_values(valid_trend_data, field):
    valid_trend_data[field] = -1

    with pytest.raises(ValueError):
        TrendAnalysis(**valid_trend_data)


@pytest.mark.parametrize(
    "field",
    ["bullish_score", "bearish_score"],
)
def test_scores_accept_zero(valid_trend_data, field):
    valid_trend_data[field] = 0

    analysis = TrendAnalysis(**valid_trend_data)

    assert getattr(analysis, field) == 0


def test_trend_analysis_accepts_both_positive_scores(valid_trend_data):
    valid_trend_data["bullish_score"] = 4
    valid_trend_data["bearish_score"] = 3

    analysis = TrendAnalysis(**valid_trend_data)

    assert analysis.bullish_score == 4
    assert analysis.bearish_score == 3


def test_trend_analysis_is_immutable(valid_trend_data):
    analysis = TrendAnalysis(**valid_trend_data)

    with pytest.raises(AttributeError):
        analysis.direction = TrendDirection.BEARISH
