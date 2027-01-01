
import pytest

from trading_lab.domain.models.momentum_analysis import (
    MomentumAnalysis,
    MomentumDirection,
    MomentumStrength,
)


@pytest.fixture
def valid_momentum_data():
    return {
        "direction": MomentumDirection.BULLISH,
        "strength": MomentumStrength.STRONG,
        "rsi_value": 65.5,
        "macd_value": 2.5,
        "macd_signal": 1.8,
        "momentum_score": 4,
    }


def test_momentum_analysis_creation(valid_momentum_data):
    analysis = MomentumAnalysis(**valid_momentum_data)

    assert analysis.direction == MomentumDirection.BULLISH
    assert analysis.strength == MomentumStrength.STRONG
    assert analysis.rsi_value == 65.5
    assert analysis.macd_value == 2.5
    assert analysis.macd_signal == 1.8
    assert analysis.momentum_score == 4


@pytest.mark.parametrize("direction", list(MomentumDirection))
def test_momentum_analysis_accepts_all_directions(
    valid_momentum_data, direction
):
    valid_momentum_data["direction"] = direction

    analysis = MomentumAnalysis(**valid_momentum_data)

    assert analysis.direction == direction


@pytest.mark.parametrize("strength", list(MomentumStrength))
def test_momentum_analysis_accepts_all_strengths(
    valid_momentum_data, strength
):
    valid_momentum_data["strength"] = strength

    analysis = MomentumAnalysis(**valid_momentum_data)

    assert analysis.strength == strength


@pytest.mark.parametrize(
    "field",
    ["direction", "strength"],
)
@pytest.mark.parametrize("value", [None, "INVALID", 1])
def test_enums_reject_invalid_types(valid_momentum_data, field, value):
    valid_momentum_data[field] = value

    with pytest.raises(TypeError):
        MomentumAnalysis(**valid_momentum_data)


@pytest.mark.parametrize(
    "field",
    ["rsi_value", "macd_value", "macd_signal"],
)
@pytest.mark.parametrize("value", [None, "10", True, False])
def test_numeric_fields_reject_invalid_types(
    valid_momentum_data, field, value
):
    valid_momentum_data[field] = value

    with pytest.raises(TypeError):
        MomentumAnalysis(**valid_momentum_data)


@pytest.mark.parametrize(
    "field",
    ["rsi_value", "macd_value", "macd_signal"],
)
@pytest.mark.parametrize(
    "value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_numeric_fields_reject_non_finite_values(
    valid_momentum_data, field, value
):
    valid_momentum_data[field] = value

    with pytest.raises(ValueError):
        MomentumAnalysis(**valid_momentum_data)


@pytest.mark.parametrize("value", [-0.01, 100.01])
def test_rsi_rejects_values_outside_range(valid_momentum_data, value):
    valid_momentum_data["rsi_value"] = value

    with pytest.raises(ValueError):
        MomentumAnalysis(**valid_momentum_data)


@pytest.mark.parametrize("value", [0, 100])
def test_rsi_accepts_boundary_values(valid_momentum_data, value):
    valid_momentum_data["rsi_value"] = value

    analysis = MomentumAnalysis(**valid_momentum_data)

    assert analysis.rsi_value == value


@pytest.mark.parametrize("value", [-10.5, -1.0, 0.0, 1.5])
def test_macd_accepts_negative_and_positive_values(
    valid_momentum_data, value
):
    valid_momentum_data["macd_value"] = value

    analysis = MomentumAnalysis(**valid_momentum_data)

    assert analysis.macd_value == value


@pytest.mark.parametrize(
    "value",
    [None, 1.5, "5", True, False],
)
def test_momentum_score_rejects_invalid_types(valid_momentum_data, value):
    valid_momentum_data["momentum_score"] = value

    with pytest.raises(TypeError):
        MomentumAnalysis(**valid_momentum_data)


def test_momentum_score_rejects_negative_values(valid_momentum_data):
    valid_momentum_data["momentum_score"] = -1

    with pytest.raises(ValueError):
        MomentumAnalysis(**valid_momentum_data)


def test_momentum_score_accepts_zero(valid_momentum_data):
    valid_momentum_data["momentum_score"] = 0

    analysis = MomentumAnalysis(**valid_momentum_data)

    assert analysis.momentum_score == 0


def test_momentum_analysis_is_immutable(valid_momentum_data):
    analysis = MomentumAnalysis(**valid_momentum_data)

    with pytest.raises(AttributeError):
        analysis.direction = MomentumDirection.BEARISH
