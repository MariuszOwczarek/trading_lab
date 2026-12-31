from datetime import datetime, timezone, timedelta
from decimal import Decimal

import pytest

from trading_lab.domain.models.swing_point import (
    SwingPoint,
    SwingType,
    SwingClassification,
)
from trading_lab.domain.models.market_structure_analysis import (
    MarketStructureDirection,
)
from trading_lab.domain.services.market_structure_analyzer import (
    MarketStructureAnalyzer,
)


@pytest.fixture
def analyzer():
    return MarketStructureAnalyzer()


def create_swing(
    swing_type: SwingType,
    classification: SwingClassification,
    price: str,
    day: int,
) -> SwingPoint:
    timestamp = datetime(2026, 1, day, 16, 0, tzinfo=timezone.utc)

    return SwingPoint(
        swing_type=swing_type,
        price=Decimal(price),
        timestamp=timestamp,
        confirmed_at=timestamp + timedelta(days=1),
        classification=classification,
    )


def test_bullish_structure(analyzer):
    swings = [
        create_swing(SwingType.HIGH, SwingClassification.HH, "110", 1),
        create_swing(SwingType.LOW, SwingClassification.HL, "100", 2),
        create_swing(SwingType.HIGH, SwingClassification.HH, "120", 3),
        create_swing(SwingType.LOW, SwingClassification.HL, "105", 4),
    ]

    as_of = datetime(2026, 1, 10, 17, 0, tzinfo=timezone.utc)
    result = analyzer.determine_direction(swings, as_of)

    assert result == MarketStructureDirection.BULLISH


def test_bearish_structure(analyzer):
    swings = [
        create_swing(SwingType.HIGH, SwingClassification.LH, "110", 1),
        create_swing(SwingType.LOW, SwingClassification.LL, "100", 2),
        create_swing(SwingType.HIGH, SwingClassification.LH, "105", 3),
        create_swing(SwingType.LOW, SwingClassification.LL, "90", 4),
    ]

    as_of = datetime(2026, 1, 10, 17, 0, tzinfo=timezone.utc)
    result = analyzer.determine_direction(swings, as_of)

    assert result == MarketStructureDirection.BEARISH


def test_mixed_highs_return_uncertain(analyzer):
    swings = [
        create_swing(SwingType.HIGH, SwingClassification.HH, "110", 1),
        create_swing(SwingType.LOW, SwingClassification.HL, "100", 2),
        create_swing(SwingType.HIGH, SwingClassification.LH, "105", 3),
        create_swing(SwingType.LOW, SwingClassification.HL, "105", 4),
    ]

    as_of = datetime(2026, 1, 10, 17, 0, tzinfo=timezone.utc)
    result = analyzer.determine_direction(swings, as_of)

    assert result == MarketStructureDirection.UNCERTAIN


def test_mixed_lows_return_uncertain(analyzer):
    swings = [
        create_swing(SwingType.HIGH, SwingClassification.HH, "110", 1),
        create_swing(SwingType.LOW, SwingClassification.HL, "100", 2),
        create_swing(SwingType.HIGH, SwingClassification.HH, "120", 3),
        create_swing(SwingType.LOW, SwingClassification.LL, "95", 4),
    ]

    as_of = datetime(2026, 1, 10, 17, 0, tzinfo=timezone.utc)
    result = analyzer.determine_direction(swings, as_of)

    assert result == MarketStructureDirection.UNCERTAIN


@pytest.mark.parametrize(
    "swings",
    [
        [],
        [
            create_swing(SwingType.HIGH, SwingClassification.HH, "110", 1),
        ],
        [
            create_swing(SwingType.HIGH, SwingClassification.HH, "110", 1),
            create_swing(SwingType.HIGH, SwingClassification.HH, "120", 2),
        ],
    ],
)
def test_insufficient_swings_return_uncertain(analyzer, swings):
    as_of = datetime(2026, 1, 10, 17, 0, tzinfo=timezone.utc)
    result = analyzer.determine_direction(swings, as_of)

    assert result == MarketStructureDirection.UNCERTAIN


def test_unconfirmed_swings_are_ignored(analyzer):
    swings = [
        create_swing(
            SwingType.HIGH, SwingClassification.HH, 110, 1
        ),
        create_swing(
            SwingType.LOW, SwingClassification.HL, 100, 2
        ),
        create_swing(
            SwingType.HIGH, SwingClassification.HH, 120, 3
        ),
        create_swing(
            SwingType.LOW, SwingClassification.HL, 105, 4
        ),
    ]

    # Wszystkie swingi są potwierdzone dopiero dzień po timestamp.
    as_of = datetime(2026, 1, 4, 17, 0, tzinfo=timezone.utc)
    result = analyzer.determine_direction(swings, as_of)

    assert result == MarketStructureDirection.UNCERTAIN


def test_confirmed_bullish_swings_return_bullish(analyzer):
    swings = [
        create_swing(
            SwingType.HIGH, SwingClassification.HH, 110, 1
        ),
        create_swing(
            SwingType.LOW, SwingClassification.HL, 100, 2
        ),
        create_swing(
            SwingType.HIGH, SwingClassification.HH, 120, 3
        ),
        create_swing(
            SwingType.LOW, SwingClassification.HL, 105, 4
        ),
    ]

    as_of = datetime(2026, 1, 10, 17, 0, tzinfo=timezone.utc)
    result = analyzer.determine_direction(swings, as_of)

    assert result == MarketStructureDirection.BULLISH


def test_as_of_must_be_timezone_aware(analyzer):
    swings = []
    as_of = datetime(2026, 1, 10, 17, 0)

    with pytest.raises(ValueError):
        analyzer.determine_direction(swings, as_of)

def test_classification_does_not_change_previous_swings(analyzer):
    swings = [
        create_swing(
            SwingType.HIGH, SwingClassification.HH, "100", 1
        ),
        create_swing(
            SwingType.HIGH, SwingClassification.HH, "110", 5
        ),
        create_swing(
            SwingType.HIGH, SwingClassification.HH, "120", 10
        ),
    ]

    first_result = analyzer.classify_swing_highs(swings[:2])
    second_result = analyzer.classify_swing_highs(swings)

    assert first_result == second_result[:2]