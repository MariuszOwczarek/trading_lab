
import math
import pytest

from trading_lab.domain.models.volatility_analysis import (
    VolatilityAnalysis,
    VolatilityLevel,
)


@pytest.fixture
def valid_analysis():
    return VolatilityAnalysis(
        level=VolatilityLevel.NORMAL,
        atr_value=2.5,
        atr_percentage=1.8,
        bb_width=0.05,
        bb_position=0.5,
    )


# Valid instances

def test_create_valid_volatility_analysis(valid_analysis):
    assert valid_analysis.level == VolatilityLevel.NORMAL
    assert valid_analysis.atr_value == 2.5
    assert valid_analysis.atr_percentage == 1.8
    assert valid_analysis.bb_width == 0.05
    assert valid_analysis.bb_position == 0.5


@pytest.mark.parametrize("level", list(VolatilityLevel))
def test_accepts_all_volatility_levels(level):
    analysis = VolatilityAnalysis(level, 2.5, 1.8, 0.05, 0.5)

    assert analysis.level == level


def test_accepts_zero_values():
    analysis = VolatilityAnalysis(
        VolatilityLevel.VERY_LOW,
        0,
        0,
        0,
        0,
    )

    assert analysis.atr_value == 0
    assert analysis.atr_percentage == 0
    assert analysis.bb_width == 0


def test_accepts_negative_bb_position():
    analysis = VolatilityAnalysis(
        VolatilityLevel.HIGH,
        2.5,
        1.8,
        0.05,
        -0.2,
    )

    assert analysis.bb_position == -0.2


def test_accepts_bb_position_greater_than_one():
    analysis = VolatilityAnalysis(
        VolatilityLevel.HIGH,
        2.5,
        1.8,
        0.05,
        1.5,
    )

    assert analysis.bb_position == 1.5


# Level validation

@pytest.mark.parametrize("level", ["NORMAL", 1, None])
def test_rejects_invalid_level(level):
    with pytest.raises(TypeError):
        VolatilityAnalysis(level, 2.5, 1.8, 0.05, 0.5)


# Numeric type validation

@pytest.mark.parametrize(
    "field",
    ["atr_value", "atr_percentage", "bb_width", "bb_position"],
)
@pytest.mark.parametrize("value", ["1.5", None, True])
def test_rejects_invalid_numeric_types(field, value):
    data = {
        "level": VolatilityLevel.NORMAL,
        "atr_value": 2.5,
        "atr_percentage": 1.8,
        "bb_width": 0.05,
        "bb_position": 0.5,
    }

    data[field] = value

    with pytest.raises(TypeError):
        VolatilityAnalysis(**data)


# Finite validation

@pytest.mark.parametrize(
    "field",
    ["atr_value", "atr_percentage", "bb_width", "bb_position"],
)
@pytest.mark.parametrize(
    "value",
    [math.nan, math.inf, -math.inf],
)
def test_rejects_non_finite_values(field, value):
    data = {
        "level": VolatilityLevel.NORMAL,
        "atr_value": 2.5,
        "atr_percentage": 1.8,
        "bb_width": 0.05,
        "bb_position": 0.5,
    }

    data[field] = value

    with pytest.raises(ValueError):
        VolatilityAnalysis(**data)


# Non-negative validation

@pytest.mark.parametrize(
    "field",
    ["atr_value", "atr_percentage", "bb_width"],
)
def test_rejects_negative_values(field):
    data = {
        "level": VolatilityLevel.NORMAL,
        "atr_value": 2.5,
        "atr_percentage": 1.8,
        "bb_width": 0.05,
        "bb_position": 0.5,
    }

    data[field] = -1.0

    with pytest.raises(ValueError):
        VolatilityAnalysis(**data)


def test_accepts_integer_numeric_values():
    analysis = VolatilityAnalysis(
        VolatilityLevel.NORMAL,
        2,
        1,
        0,
        1,
    )

    assert analysis.atr_value == 2
    assert analysis.atr_percentage == 1
