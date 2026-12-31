from datetime import datetime, timezone
from decimal import Decimal

import pytest

from trading_lab.domain.models.market_snapshot import MarketSnapshot
from trading_lab.domain.models.market_state import MarketState, MarketRegime
from trading_lab.domain.models.trend_analysis import TrendAnalysis, TrendDirection, TrendStrength
from trading_lab.domain.models.momentum_analysis import (
    MomentumAnalysis,
    MomentumDirection,
    MomentumStrength,
)
from trading_lab.domain.models.volume_analysis import VolumeAnalysis, VolumeLevel
from trading_lab.domain.models.support_resistance import (
    SupportResistanceLevel,
    LevelType,
)
from trading_lab.domain.services.trend_following_strategy import TrendFollowingStrategy




from trading_lab.domain.models.trading_signal import SignalType



@pytest.fixture
def support_resistance_levels():
    now = datetime(2026, 12, 29, tzinfo=timezone.utc)

    return [
        SupportResistanceLevel(
            price=Decimal("245.00"),
            level_type=LevelType.SUPPORT,
            touches=3,
            first_seen=now,
            last_seen=now,
        ),
        SupportResistanceLevel(
            price=Decimal("255.00"),
            level_type=LevelType.RESISTANCE,
            touches=2,
            first_seen=now,
            last_seen=now,
        ),
        SupportResistanceLevel(
            price=Decimal("251.00"),
            level_type=LevelType.RESISTANCE,
            touches=4,
            first_seen=now,
            last_seen=now,
        ),
        SupportResistanceLevel(
            price=Decimal("260.00"),
            level_type=LevelType.RESISTANCE,
            touches=1,
            first_seen=now,
            last_seen=now,
        ),
    ]


@pytest.fixture
def market_snapshot():
    return MarketSnapshot(
        symbol="CDR",
        instrument_id=1,
        timeframe="1D",
        timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
        close=250.00,
        rsi=55.0,
        adx=30.0,
        macd=5.0,
        macd_signal=4.0,
        atr=8.0,
        plus_di=25.0,
        minus_di=10.0,
        bb_middle=245.0,
        bb_upper=260.0,
        bb_lower=230.0,
        ema_20=245.0,
        sma_20=243.0,
        volume=1000,
        volume_sma_20=1000.0,
    )


@pytest.fixture
def strategy(support_resistance_levels, market_snapshot):
    # Pozostałe modele są potrzebne konstruktorowi,
    # ale get_nearest_resistance() ich nie wykorzystuje.
    market_state = MarketState(
        regime=MarketRegime.TRENDING,
        timestamp=market_snapshot.timestamp,
    )

    trend_analysis = TrendAnalysis(
        direction=TrendDirection.BULLISH,
        strength=TrendStrength.STRONG,
        bullish_score=3,
        bearish_score=0,
        adx_value=30.0,
    )

    momentum_analysis = MomentumAnalysis(
        direction=MomentumDirection.BULLISH,
        strength=MomentumStrength.STRONG,
        rsi_value=55.0,
        macd_value=5.0,
        macd_signal=4.0,
        momentum_score=3,
    )

    volume_analysis = VolumeAnalysis(
        level=VolumeLevel.NORMAL,
        current_volume=1000,
        average_volume=1000,
        volume_ratio=1.0,
    )

    return TrendFollowingStrategy(
        market_state=market_state,
        trend_analysis=trend_analysis,
        momentum_analysis=momentum_analysis,
        volume_analysis=volume_analysis,
        market_snapshot=market_snapshot,
        support_resistance_levels=support_resistance_levels,
    )


def test_get_nearest_resistance_returns_closest_level(strategy):
    result = strategy.get_nearest_resistance()

    assert result is not None
    assert result.price == Decimal("251.00")
    assert result.level_type == LevelType.RESISTANCE


def test_get_nearest_resistance_returns_none_without_resistance(strategy):
    strategy.support_resistance_levels = []

    assert strategy.get_nearest_resistance() is None


def test_get_nearest_resistance_ignores_resistance_below_price(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("240.00"),
            level_type=LevelType.RESISTANCE,
            touches=2,
            first_seen=datetime(2026, 12, 1, tzinfo=timezone.utc),
            last_seen=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]

    assert strategy.get_nearest_resistance() is None


def test_get_nearest_resistance_ignores_support_levels(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("260.00"),
            level_type=LevelType.SUPPORT,
            touches=3,
            first_seen=datetime(2026, 12, 1, tzinfo=timezone.utc),
            last_seen=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]

    assert strategy.get_nearest_resistance() is None


def test_get_nearest_resistance_ignores_level_equal_to_market_price(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("250.00"),
            level_type=LevelType.RESISTANCE,
            touches=2,
            first_seen=datetime(2026, 12, 1, tzinfo=timezone.utc),
            last_seen=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]

    assert strategy.get_nearest_resistance() is None


def test_entry_too_close_to_resistance_returns_true(strategy):
    strategy.market_snapshot = strategy.market_snapshot.__class__(
        **{
            **{
                field: getattr(strategy.market_snapshot, field)
                for field in strategy.market_snapshot.__dataclass_fields__
            },
            "close": 250.0,
        }
    )

    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("251.00"),
            level_type=LevelType.RESISTANCE,
            touches=3,
            first_seen=datetime(2026, 12, 1, tzinfo=timezone.utc),
            last_seen=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]

    assert strategy.is_entry_too_close_to_resistance() is True


def test_entry_not_too_close_to_resistance_returns_false(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("255.00"),
            level_type=LevelType.RESISTANCE,
            touches=3,
            first_seen=datetime(2026, 12, 1, tzinfo=timezone.utc),
            last_seen=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]

    assert strategy.is_entry_too_close_to_resistance() is False


def test_entry_ignores_resistance_below_price(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("245.00"),
            level_type=LevelType.RESISTANCE,
            touches=3,
            first_seen=datetime(2026, 12, 1, tzinfo=timezone.utc),
            last_seen=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]

    assert strategy.is_entry_too_close_to_resistance() is False


def test_entry_returns_false_without_resistance(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("245.00"),
            level_type=LevelType.SUPPORT,
            touches=3,
            first_seen=datetime(2026, 12, 1, tzinfo=timezone.utc),
            last_seen=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]

    assert strategy.is_entry_too_close_to_resistance() is False


def test_entry_at_exact_one_percent_distance_returns_true(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("252.50"),
            level_type=LevelType.RESISTANCE,
            touches=3,
            first_seen=datetime(2026, 12, 1, tzinfo=timezone.utc),
            last_seen=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]

    assert strategy.is_entry_too_close_to_resistance() is True





def test_generate_signal_uncertain_regime(strategy):
    strategy.market_state = MarketState(
        regime=MarketRegime.UNCERTAIN,
        timestamp=strategy.market_snapshot.timestamp
    )

    signal = strategy.generate_signal()

    assert signal.signal_type == SignalType.NO_TRADE
    assert signal.reason == "Market regime is uncertain"


def test_generate_signal_ranging_regime(strategy):
    strategy.market_state = MarketState(
        regime=MarketRegime.RANGING,
        timestamp=strategy.market_snapshot.timestamp
    )

    signal = strategy.generate_signal()

    assert signal.signal_type == SignalType.NO_TRADE
    assert signal.reason == "Market is ranging"


def test_generate_signal_buy_when_resistance_is_far(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("255.00"),
            level_type=LevelType.RESISTANCE,
            touches=2,
            first_seen=strategy.market_snapshot.timestamp,
            last_seen=strategy.market_snapshot.timestamp
        )
    ]

    signal = strategy.generate_signal()

    assert signal.signal_type == SignalType.BUY
    assert signal.reason == "Bullish trend confirmed by momentum"


def test_generate_signal_no_trade_when_resistance_is_close(strategy):
    strategy.support_resistance_levels = [
        SupportResistanceLevel(
            price=Decimal("251.00"),
            level_type=LevelType.RESISTANCE,
            touches=2,
            first_seen=strategy.market_snapshot.timestamp,
            last_seen=strategy.market_snapshot.timestamp
        )
    ]

    signal = strategy.generate_signal()

    assert signal.signal_type == SignalType.NO_TRADE
    assert signal.reason == "Entry too close to resistance"


def test_generate_signal_sell_when_bearish(strategy):
    strategy.trend_analysis = TrendAnalysis(
        direction=TrendDirection.BEARISH,
        strength=TrendStrength.STRONG,
        bullish_score=0,
        bearish_score=3,
        adx_value=30.0
    )

    strategy.momentum_analysis = MomentumAnalysis(
        direction=MomentumDirection.BEARISH,
        strength=MomentumStrength.STRONG,
        rsi_value=40.0,
        macd_value=-5.0,
        macd_signal=-4.0,
        momentum_score=-3
    )

    signal = strategy.generate_signal()

    assert signal.signal_type == SignalType.SELL
    assert signal.reason == "Bearish trend confirmed by momentum"


def test_generate_signal_no_trade_when_trend_and_momentum_disagree(strategy):
    strategy.momentum_analysis = MomentumAnalysis(
        direction=MomentumDirection.BEARISH,
        strength=MomentumStrength.STRONG,
        rsi_value=40.0,
        macd_value=-5.0,
        macd_signal=-4.0,
        momentum_score=-3
    )

    signal = strategy.generate_signal()

    assert signal.signal_type == SignalType.NO_TRADE
    assert signal.reason == "Trend not confirmed by momentum"