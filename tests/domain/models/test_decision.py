
from datetime import datetime, timezone
from enum import Enum

import pytest

from trading_lab.domain.models.decision import Decision, DecisionSignal


@pytest.fixture
def valid_decision_data():
    return {
        "decision_id": 1,
        "symbol": "gpw:CDR",
        "timestamp": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
        "market_timestamp": datetime(2026, 1, 1, 11, 0, tzinfo=timezone.utc),
        "signal": DecisionSignal.BUY,
        "market_regime": "STRONG_BULLISH",
        "reason": "Strong bullish trend with positive momentum",
        "risk_approved": True,
        "risk_reason": "Risk within portfolio limits",
    }


def test_decision_creation(valid_decision_data):
    decision = Decision(**valid_decision_data)

    assert decision.decision_id == 1
    assert decision.symbol == "gpw:CDR"
    assert decision.signal == DecisionSignal.BUY
    assert decision.risk_approved is True


@pytest.mark.parametrize("value", [0, -1])
def test_decision_id_rejects_non_positive_values(valid_decision_data, value):
    valid_decision_data["decision_id"] = value

    with pytest.raises(ValueError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("value", [True, False, 1.5, "1", None])
def test_decision_id_rejects_invalid_types(valid_decision_data, value):
    valid_decision_data["decision_id"] = value

    with pytest.raises(TypeError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("value", [None, 123, True])
def test_symbol_rejects_invalid_types(valid_decision_data, value):
    valid_decision_data["symbol"] = value

    with pytest.raises(TypeError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("value", ["", "   "])
def test_symbol_rejects_empty_values(valid_decision_data, value):
    valid_decision_data["symbol"] = value

    with pytest.raises(ValueError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("field", ["timestamp", "market_timestamp"])
def test_timestamps_reject_invalid_types(valid_decision_data, field):
    valid_decision_data[field] = "2026-01-01"

    with pytest.raises(TypeError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("field", ["timestamp", "market_timestamp"])
def test_timestamps_must_be_timezone_aware(valid_decision_data, field):
    valid_decision_data[field] = datetime(2026, 1, 1)

    with pytest.raises(ValueError):
        Decision(**valid_decision_data)


def test_signal_rejects_invalid_type(valid_decision_data):
    valid_decision_data["signal"] = "BUY"

    with pytest.raises(TypeError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("field", ["market_regime", "reason", "risk_reason"])
def test_text_fields_reject_invalid_types(valid_decision_data, field):
    valid_decision_data[field] = None

    with pytest.raises(TypeError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("field", ["market_regime", "reason", "risk_reason"])
@pytest.mark.parametrize("value", ["", "   "])
def test_text_fields_reject_empty_values(valid_decision_data, field, value):
    valid_decision_data[field] = value

    with pytest.raises(ValueError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("value", [1, 0, "True", None])
def test_risk_approved_rejects_invalid_types(valid_decision_data, value):
    valid_decision_data["risk_approved"] = value

    with pytest.raises(TypeError):
        Decision(**valid_decision_data)


@pytest.mark.parametrize("signal", list(DecisionSignal))
def test_decision_accepts_all_signals(valid_decision_data, signal):
    valid_decision_data["signal"] = signal

    decision = Decision(**valid_decision_data)

    assert decision.signal == signal


def test_decision_is_immutable(valid_decision_data):
    decision = Decision(**valid_decision_data)

    with pytest.raises(AttributeError):
        decision.symbol = "gpw:PKN"
