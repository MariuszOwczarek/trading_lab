
from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from trading_lab.domain.models.swing_point import (
    SwingPoint,
    SwingType,
    SwingClassification,
)


@pytest.fixture
def valid_swing_point():
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    return SwingPoint(
        swing_type=SwingType.HIGH,
        price=Decimal("150.50"),
        timestamp=timestamp,
        confirmed_at=timestamp + timedelta(hours=2),
        classification=SwingClassification.HH,
    )


# Valid instances

def test_create_valid_swing_point(valid_swing_point):
    assert valid_swing_point.swing_type == SwingType.HIGH
    assert valid_swing_point.price == Decimal("150.50")
    assert valid_swing_point.classification == SwingClassification.HH


def test_swing_point_accepts_none_classification():
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    point = SwingPoint(
        SwingType.LOW,
        Decimal("100"),
        timestamp,
        timestamp,
    )

    assert point.classification is None


@pytest.mark.parametrize("swing_type", ["HIGH", 1, None])
def test_rejects_invalid_swing_type(swing_type):
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    with pytest.raises(TypeError):
        SwingPoint(swing_type, Decimal("100"), timestamp, timestamp)


@pytest.mark.parametrize("classification", ["HH", 1, True])
def test_rejects_invalid_classification(classification):
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    with pytest.raises(TypeError):
        SwingPoint(
            SwingType.HIGH,
            Decimal("100"),
            timestamp,
            timestamp,
            classification,
        )


# Price validation

@pytest.mark.parametrize("price", [100, 100.0, "100", None])
def test_rejects_invalid_price_type(price):
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    with pytest.raises(TypeError):
        SwingPoint(SwingType.HIGH, price, timestamp, timestamp)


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
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    with pytest.raises(ValueError):
        SwingPoint(SwingType.HIGH, price, timestamp, timestamp)


# Timestamp validation

@pytest.mark.parametrize("timestamp", ["2026-01-01", None, 123])
def test_rejects_invalid_timestamp_type(timestamp):
    valid_time = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    with pytest.raises(TypeError):
        SwingPoint(SwingType.HIGH, Decimal("100"), timestamp, valid_time)


@pytest.mark.parametrize("confirmed_at", ["2026-01-01", None, 123])
def test_rejects_invalid_confirmed_at_type(confirmed_at):
    valid_time = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    with pytest.raises(TypeError):
        SwingPoint(SwingType.HIGH, Decimal("100"), valid_time, confirmed_at)


def test_rejects_naive_timestamp():
    timestamp = datetime(2026, 1, 1, 10, 0)
    confirmed_at = datetime(2026, 1, 1, 12, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    with pytest.raises(ValueError):
        SwingPoint(SwingType.HIGH, Decimal("100"), timestamp, confirmed_at)


def test_rejects_naive_confirmed_at():
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))
    confirmed_at = datetime(2026, 1, 1, 12, 0)

    with pytest.raises(ValueError):
        SwingPoint(SwingType.HIGH, Decimal("100"), timestamp, confirmed_at)


def test_rejects_confirmed_at_before_timestamp():
    timestamp = datetime(2026, 1, 1, 12, 0, tzinfo=ZoneInfo("Europe/Warsaw"))
    confirmed_at = timestamp - timedelta(hours=1)

    with pytest.raises(ValueError):
        SwingPoint(SwingType.HIGH, Decimal("100"), timestamp, confirmed_at)


def test_accepts_confirmed_at_equal_to_timestamp():
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    point = SwingPoint(
        SwingType.HIGH,
        Decimal("100"),
        timestamp,
        timestamp,
    )

    assert point.confirmed_at == point.timestamp


# Enum coverage

@pytest.mark.parametrize("swing_type", list(SwingType))
def test_accepts_all_swing_types(swing_type):
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    point = SwingPoint(swing_type, Decimal("100"), timestamp, timestamp)

    assert point.swing_type == swing_type


@pytest.mark.parametrize("classification", list(SwingClassification))
def test_accepts_all_swing_classifications(classification):
    timestamp = datetime(2026, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    point = SwingPoint(
        SwingType.HIGH,
        Decimal("100"),
        timestamp,
        timestamp,
        classification,
    )

    assert point.classification == classification
