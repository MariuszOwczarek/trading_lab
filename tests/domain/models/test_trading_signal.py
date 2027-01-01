
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from trading_lab.domain.models.trading_signal import TradingSignal, SignalType


@pytest.fixture
def valid_signal_data():
    return {
        "symbol": "gpw:CDR",
        "signal_type": SignalType.BUY,
        "timestamp": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
        "price": Decimal("150.50"),
        "reason": "Strong bullish trend with positive momentum",
    }


def test_trading_signal_creation(valid_signal_data):
    signal = TradingSignal(**valid_signal_data)

    assert signal.symbol == "gpw:CDR"
    assert signal.signal_type == SignalType.BUY
    assert signal.price == Decimal("150.50")
    assert signal.reason == "Strong bullish trend with positive momentum"


@pytest.mark.parametrize("value", [None, 123, True])
def test_symbol_rejects_invalid_types(valid_signal_data, value):
    valid_signal_data["symbol"] = value

    with pytest.raises(TypeError):
        TradingSignal(**valid_signal_data)


@pytest.mark.parametrize("value", ["", "   "])
def test_symbol_rejects_empty_values(valid_signal_data, value):
    valid_signal_data["symbol"] = value

    with pytest.raises(ValueError):
        TradingSignal(**valid_signal_data)


def test_signal_type_rejects_invalid_type(valid_signal_data):
    valid_signal_data["signal_type"] = "BUY"

    with pytest.raises(TypeError):
        TradingSignal(**valid_signal_data)


@pytest.mark.parametrize("signal_type", list(SignalType))
def test_trading_signal_accepts_all_signal_types(
    valid_signal_data, signal_type
):
    valid_signal_data["signal_type"] = signal_type

    signal = TradingSignal(**valid_signal_data)

    assert signal.signal_type == signal_type


def test_timestamp_rejects_invalid_type(valid_signal_data):
    valid_signal_data["timestamp"] = "2026-01-01"

    with pytest.raises(TypeError):
        TradingSignal(**valid_signal_data)


def test_timestamp_must_be_timezone_aware(valid_signal_data):
    valid_signal_data["timestamp"] = datetime(2026, 1, 1)

    with pytest.raises(ValueError):
        TradingSignal(**valid_signal_data)


@pytest.mark.parametrize(
    "value",
    [
        150.50,
        150,
        "150.50",
        None,
        True,
    ],
)
def test_price_rejects_invalid_types(valid_signal_data, value):
    valid_signal_data["price"] = value

    with pytest.raises(TypeError):
        TradingSignal(**valid_signal_data)


@pytest.mark.parametrize(
    "value",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_price_rejects_non_finite_values(valid_signal_data, value):
    valid_signal_data["price"] = value

    with pytest.raises(ValueError):
        TradingSignal(**valid_signal_data)


@pytest.mark.parametrize(
    "value",
    [
        Decimal("0"),
        Decimal("-0.01"),
        Decimal("-100"),
    ],
)
def test_price_rejects_non_positive_values(valid_signal_data, value):
    valid_signal_data["price"] = value

    with pytest.raises(ValueError):
        TradingSignal(**valid_signal_data)


@pytest.mark.parametrize("value", [None, 123, True])
def test_reason_rejects_invalid_types(valid_signal_data, value):
    valid_signal_data["reason"] = value

    with pytest.raises(TypeError):
        TradingSignal(**valid_signal_data)


@pytest.mark.parametrize("value", ["", "   "])
def test_reason_rejects_empty_values(valid_signal_data, value):
    valid_signal_data["reason"] = value

    with pytest.raises(ValueError):
        TradingSignal(**valid_signal_data)


def test_trading_signal_is_immutable(valid_signal_data):
    signal = TradingSignal(**valid_signal_data)

    with pytest.raises(AttributeError):
        signal.price = Decimal("200")
