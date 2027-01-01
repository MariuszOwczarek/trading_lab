import pytest

from trading_lab.domain.services.feature_engineering import FeatureEngineering
from trading_lab.domain.models.candle import Candle



from datetime import datetime, timezone
from decimal import Decimal

import pytest

from trading_lab.domain.models.candle import Candle


@pytest.fixture
def valid_candles():
    return [
        Candle(
            symbol="CDR",
            timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
            open=Decimal("100"),
            high=Decimal("110"),
            low=Decimal("90"),
            close=Decimal("105"),
            volume=1000,
        )
    ]

def test_init_accepts_valid_candle_list(valid_candles):
    feature_engineering = FeatureEngineering(valid_candles)

    assert feature_engineering.candles == valid_candles


def test_init_raises_type_error_when_candles_is_not_list():
    with pytest.raises(TypeError):
        FeatureEngineering("not a list")


def test_init_raises_value_error_when_candles_is_empty():
    with pytest.raises(ValueError):
        FeatureEngineering([])


def test_init_raises_type_error_when_list_contains_invalid_element(valid_candles):
    invalid_candles = [*valid_candles, "not a Candle"]

    with pytest.raises(TypeError):
        FeatureEngineering(invalid_candles)