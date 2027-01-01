
from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from trading_lab.domain.models.market_structure_analysis import (
    MarketStructureAnalysis,
    MarketStructureDirection,
)
from trading_lab.domain.models.swing_point import (
    SwingPoint,
    SwingType,
    SwingClassification,
)


@pytest.fixture
def timestamp():
    return datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )


@pytest.fixture
def high_swing(timestamp):
    return SwingPoint(
        swing_type=SwingType.HIGH,
        price=Decimal("150"),
        timestamp=timestamp,
        confirmed_at=timestamp + timedelta(hours=1),
        classification=SwingClassification.HH,
    )


@pytest.fixture
def low_swing(timestamp):
    return SwingPoint(
        swing_type=SwingType.LOW,
        price=Decimal("100"),
        timestamp=timestamp,
        confirmed_at=timestamp + timedelta(hours=1),
        classification=SwingClassification.HL,
    )


@pytest.fixture
def valid_analysis(high_swing, low_swing):
    return MarketStructureAnalysis(
        swings=[high_swing, low_swing],
        latest_swings={
            SwingClassification.HH: [high_swing],
            SwingClassification.HL: [low_swing],
        },
        direction=MarketStructureDirection.BULLISH,
    )


# Valid instances

def test_create_valid_market_structure_analysis(valid_analysis):
    assert len(valid_analysis.swings) == 2
    assert valid_analysis.direction == MarketStructureDirection.BULLISH


def test_accepts_empty_collections():
    analysis = MarketStructureAnalysis(
        swings=[],
        latest_swings={},
        direction=MarketStructureDirection.UNCERTAIN,
    )

    assert analysis.swings == []
    assert analysis.latest_swings == {}


@pytest.mark.parametrize("direction", list(MarketStructureDirection))
def test_accepts_all_market_structure_directions(direction):
    analysis = MarketStructureAnalysis([], {}, direction)

    assert analysis.direction == direction


# Swings validation

@pytest.mark.parametrize("swings", [None, {}, "invalid", 123])
def test_rejects_invalid_swings_type(swings):
    with pytest.raises(TypeError):
        MarketStructureAnalysis(
            swings=swings,
            latest_swings={},
            direction=MarketStructureDirection.UNCERTAIN,
        )


def test_rejects_invalid_swing_elements():
    with pytest.raises(TypeError):
        MarketStructureAnalysis(
            swings=["invalid"],
            latest_swings={},
            direction=MarketStructureDirection.UNCERTAIN,
        )


# Latest swings validation

@pytest.mark.parametrize("latest_swings", [None, [], "invalid", 123])
def test_rejects_invalid_latest_swings_type(latest_swings):
    with pytest.raises(TypeError):
        MarketStructureAnalysis(
            swings=[],
            latest_swings=latest_swings,
            direction=MarketStructureDirection.UNCERTAIN,
        )


def test_rejects_invalid_latest_swings_key():
    with pytest.raises(TypeError):
        MarketStructureAnalysis(
            swings=[],
            latest_swings={"HH": []},
            direction=MarketStructureDirection.UNCERTAIN,
        )


@pytest.mark.parametrize("points", [None, "invalid", 123, ()])
def test_rejects_invalid_latest_swings_value(points):
    with pytest.raises(TypeError):
        MarketStructureAnalysis(
            swings=[],
            latest_swings={SwingClassification.HH: points},
            direction=MarketStructureDirection.UNCERTAIN,
        )


def test_rejects_invalid_swing_in_latest_swings():
    with pytest.raises(TypeError):
        MarketStructureAnalysis(
            swings=[],
            latest_swings={SwingClassification.HH: ["invalid"]},
            direction=MarketStructureDirection.UNCERTAIN,
        )


def test_rejects_classification_mismatch(high_swing):
    with pytest.raises(ValueError):
        MarketStructureAnalysis(
            swings=[high_swing],
            latest_swings={
                SwingClassification.LL: [high_swing],
            },
            direction=MarketStructureDirection.BULLISH,
        )


# Direction validation

@pytest.mark.parametrize("direction", ["BULLISH", 1, None])
def test_rejects_invalid_direction(direction):
    with pytest.raises(TypeError):
        MarketStructureAnalysis(
            swings=[],
            latest_swings={},
            direction=direction,
        )
