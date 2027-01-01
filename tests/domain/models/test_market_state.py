
from datetime import datetime, timezone

import pytest

from trading_lab.domain.models.market_state import MarketState, MarketRegime


@pytest.fixture
def valid_market_state_data():
    return {
        "regime": MarketRegime.TRENDING,
        "timestamp": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
    }


def test_market_state_creation(valid_market_state_data):
    market_state = MarketState(**valid_market_state_data)

    assert market_state.regime == MarketRegime.TRENDING
    assert market_state.timestamp == valid_market_state_data["timestamp"]


@pytest.mark.parametrize("regime", list(MarketRegime))
def test_market_state_accepts_all_regimes(valid_market_state_data, regime):
    valid_market_state_data["regime"] = regime

    market_state = MarketState(**valid_market_state_data)

    assert market_state.regime == regime


@pytest.mark.parametrize(
    "value",
    ["TRENDING", "RANGING", "UNCERTAIN", None, 1],
)
def test_market_state_rejects_invalid_regime(
    valid_market_state_data, value
):
    valid_market_state_data["regime"] = value

    with pytest.raises(TypeError):
        MarketState(**valid_market_state_data)


def test_timestamp_rejects_invalid_type(valid_market_state_data):
    valid_market_state_data["timestamp"] = "2026-01-01"

    with pytest.raises(TypeError):
        MarketState(**valid_market_state_data)


def test_timestamp_must_be_timezone_aware(valid_market_state_data):
    valid_market_state_data["timestamp"] = datetime(2026, 1, 1)

    with pytest.raises(ValueError):
        MarketState(**valid_market_state_data)


def test_market_state_is_immutable(valid_market_state_data):
    market_state = MarketState(**valid_market_state_data)

    with pytest.raises(AttributeError):
        market_state.regime = MarketRegime.RANGING
