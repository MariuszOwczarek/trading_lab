import math
from datetime import datetime, timezone

import pytest

from trading_lab.domain.models.market_snapshot import MarketSnapshot


@pytest.fixture
def valid_snapshot_data():
    return {
        "symbol": "gpw:CDR",
        "instrument_id": 1,
        "timeframe": "1D",
        "timestamp": datetime(2026, 1, 1, tzinfo=timezone.utc),
        "close": 150.0,
        "rsi": 55.0,
        "adx": 25.0,
        "macd": 1.5,
        "macd_signal": 1.0,
        "atr": 3.5,
        "plus_di": 30.0,
        "minus_di": 20.0,
        "bb_middle": 150.0,
        "bb_upper": 160.0,
        "bb_lower": 140.0,
        "ema_20": 149.0,
        "sma_20": 148.0,
        "volume": 10000,
        "volume_sma_20": 9500.0,
    }


def test_market_snapshot_creation(valid_snapshot_data):
    snapshot = MarketSnapshot(**valid_snapshot_data)

    assert snapshot.symbol == "gpw:CDR"
    assert snapshot.instrument_id == 1
    assert snapshot.timeframe == "1D"


@pytest.mark.parametrize(
    "field",
    [
        "close", "rsi", "adx", "macd", "macd_signal",
        "atr", "plus_di", "minus_di", "bb_middle",
        "bb_upper", "bb_lower", "ema_20", "sma_20",
        "volume_sma_20",
    ],
)
@pytest.mark.parametrize("value", [None, "100", True, False])
def test_numeric_fields_reject_invalid_types(
    valid_snapshot_data, field, value
):
    valid_snapshot_data[field] = value

    with pytest.raises(TypeError):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "value",
    [float("nan"), float("inf"), float("-inf")],
)
@pytest.mark.parametrize(
    "field",
    [
        "close", "rsi", "adx", "macd", "macd_signal",
        "atr", "plus_di", "minus_di", "bb_middle",
        "bb_upper", "bb_lower", "ema_20", "sma_20",
        "volume_sma_20",
    ],
)
def test_numeric_fields_reject_non_finite_values(
    valid_snapshot_data, field, value
):
    valid_snapshot_data[field] = value

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize("value", [-0.01, 100.01])
def test_rsi_rejects_values_outside_range(valid_snapshot_data, value):
    valid_snapshot_data["rsi"] = value

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize("value", [-0.01, 100.01])
def test_adx_rejects_values_outside_range(valid_snapshot_data, value):
    valid_snapshot_data["adx"] = value

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize("field", ["plus_di", "minus_di"])
@pytest.mark.parametrize("value", [-0.01, 100.01])
def test_directional_indicators_reject_values_outside_range(
    valid_snapshot_data, field, value
):
    valid_snapshot_data[field] = value

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "field",
    [
        "close", "atr", "bb_middle",
        "ema_20", "sma_20", "volume_sma_20",
    ],
)
def test_non_negative_fields_reject_negative_values(
    valid_snapshot_data, field
):
    valid_snapshot_data[field] = -1.0

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("bb_upper", 149.0),
        ("bb_lower", 151.0),
    ],
)
def test_bollinger_bands_validate_middle_relationship(
    valid_snapshot_data, field, value
):
    valid_snapshot_data[field] = value

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


def test_bollinger_upper_cannot_be_lower_than_lower(valid_snapshot_data):
    valid_snapshot_data["bb_upper"] = 145.0
    valid_snapshot_data["bb_lower"] = 146.0

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "value",
    [None, "", "   ", 123],
)
def test_symbol_rejects_invalid_values(valid_snapshot_data, value):
    valid_snapshot_data["symbol"] = value

    if not isinstance(value, str):
        expected_exception = TypeError
    else:
        expected_exception = ValueError

    with pytest.raises(expected_exception):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "value",
    [None, "", "   ", 123],
)
def test_timeframe_rejects_invalid_values(valid_snapshot_data, value):
    valid_snapshot_data["timeframe"] = value

    if not isinstance(value, str):
        expected_exception = TypeError
    else:
        expected_exception = ValueError

    with pytest.raises(expected_exception):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "value",
    [0, -1, True, 1.5, "1"],
)
def test_instrument_id_rejects_invalid_values(valid_snapshot_data, value):
    valid_snapshot_data["instrument_id"] = value

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "value",
    [-1, 1.5, True, "100", None],
)
def test_volume_rejects_invalid_values(valid_snapshot_data, value):
    valid_snapshot_data["volume"] = value

    with pytest.raises((TypeError, ValueError)):
        MarketSnapshot(**valid_snapshot_data)


def test_timestamp_must_be_datetime(valid_snapshot_data):
    valid_snapshot_data["timestamp"] = "2026-01-01"

    with pytest.raises(TypeError):
        MarketSnapshot(**valid_snapshot_data)


def test_timestamp_must_be_timezone_aware(valid_snapshot_data):
    valid_snapshot_data["timestamp"] = datetime(2026, 1, 1)

    with pytest.raises(ValueError):
        MarketSnapshot(**valid_snapshot_data)


def test_market_snapshot_is_immutable(valid_snapshot_data):
    snapshot = MarketSnapshot(**valid_snapshot_data)

    with pytest.raises(AttributeError):
        snapshot.close = 200.0
