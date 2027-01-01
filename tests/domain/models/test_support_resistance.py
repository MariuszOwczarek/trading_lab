
from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from trading_lab.domain.models.support_resistance import (
    SupportResistanceLevel,
    LevelType,
)


@pytest.fixture
def valid_level():
    first_seen = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    return SupportResistanceLevel(
        price=Decimal("100.50"),
        level_type=LevelType.SUPPORT,
        touches=3,
        first_seen=first_seen,
        last_seen=first_seen + timedelta(days=2),
    )


# Valid instances

def test_create_valid_support_resistance_level(valid_level):
    assert valid_level.price == Decimal("100.50")
    assert valid_level.level_type == LevelType.SUPPORT
    assert valid_level.touches == 3


@pytest.mark.parametrize("level_type", list(LevelType))
def test_accepts_all_level_types(level_type):
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    level = SupportResistanceLevel(
        Decimal("100"),
        level_type,
        1,
        timestamp,
        timestamp,
    )

    assert level.level_type == level_type


# Price validation

@pytest.mark.parametrize("price", [100, 100.0, "100", None])
def test_rejects_invalid_price_type(price):
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    with pytest.raises(TypeError):
        SupportResistanceLevel(
            price, LevelType.SUPPORT, 1, timestamp, timestamp
        )


@pytest.mark.parametrize(
    "price",
    [
        Decimal("0"),
        Decimal("-1"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_rejects_invalid_price_value(price):
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    with pytest.raises(ValueError):
        SupportResistanceLevel(
            price, LevelType.SUPPORT, 1, timestamp, timestamp
        )


# Level type validation

@pytest.mark.parametrize("level_type", ["SUPPORT", 1, None])
def test_rejects_invalid_level_type(level_type):
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    with pytest.raises(TypeError):
        SupportResistanceLevel(
            Decimal("100"), level_type, 1, timestamp, timestamp
        )


# Touches validation

@pytest.mark.parametrize("touches", [1.5, "3", None, True])
def test_rejects_invalid_touches_type(touches):
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    with pytest.raises(TypeError):
        SupportResistanceLevel(
            Decimal("100"), LevelType.SUPPORT,
            touches, timestamp, timestamp
        )


@pytest.mark.parametrize("touches", [0, -1])
def test_rejects_invalid_touches_value(touches):
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    with pytest.raises(ValueError):
        SupportResistanceLevel(
            Decimal("100"), LevelType.SUPPORT,
            touches, timestamp, timestamp
        )


# Datetime type validation

@pytest.mark.parametrize("first_seen", ["2026-01-01", None, 123])
def test_rejects_invalid_first_seen_type(first_seen):
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    with pytest.raises(TypeError):
        SupportResistanceLevel(
            Decimal("100"), LevelType.SUPPORT,
            1, first_seen, timestamp
        )


@pytest.mark.parametrize("last_seen", ["2026-01-01", None, 123])
def test_rejects_invalid_last_seen_type(last_seen):
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    with pytest.raises(TypeError):
        SupportResistanceLevel(
            Decimal("100"), LevelType.SUPPORT,
            1, timestamp, last_seen
        )


# Timezone validation

def test_rejects_naive_first_seen():
    first_seen = datetime(2026, 1, 1, 10, 0)
    last_seen = datetime(
        2026, 1, 1, 12, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    with pytest.raises(ValueError):
        SupportResistanceLevel(
            Decimal("100"), LevelType.SUPPORT,
            1, first_seen, last_seen
        )


def test_rejects_naive_last_seen():
    first_seen = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )
    last_seen = datetime(2026, 1, 1, 12, 0)

    with pytest.raises(ValueError):
        SupportResistanceLevel(
            Decimal("100"), LevelType.SUPPORT,
            1, first_seen, last_seen
        )


# Chronological validation

def test_rejects_last_seen_before_first_seen():
    first_seen = datetime(
        2026, 1, 2, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )
    last_seen = first_seen - timedelta(days=1)

    with pytest.raises(ValueError):
        SupportResistanceLevel(
            Decimal("100"), LevelType.SUPPORT,
            1, first_seen, last_seen
        )


def test_accepts_equal_first_seen_and_last_seen():
    timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=ZoneInfo("Europe/Warsaw"),
    )

    level = SupportResistanceLevel(
        Decimal("100"),
        LevelType.SUPPORT,
        1,
        timestamp,
        timestamp,
    )

    assert level.first_seen == level.last_seen
