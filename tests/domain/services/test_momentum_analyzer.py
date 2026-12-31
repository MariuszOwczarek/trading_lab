from trading_lab.domain.services.momentum_analyzer import MomentumStrength, MomentumAnalyzer, MomentumDirection
from trading_lab.domain.models.market_snapshot import MarketSnapshot
import pytest 
from datetime import datetime, timezone

@pytest.mark.parametrize(
    "rsi, expected_strength",
    [
        (20, MomentumStrength.MODERATE),
        (25, MomentumStrength.MODERATE),
        (40, MomentumStrength.MODERATE),
        (40.1, MomentumStrength.MODERATE),
        (48, MomentumStrength.WEAK)
    ]
)
def test_momentum_strength(rsi, expected_strength):
    market_snapshot = MarketSnapshot(
        symbol="CDR",
        instrument_id=1,
        timeframe="1D",
        timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
        volume=1000,
        volume_sma_20=1000.0,
        close=200,
        rsi=rsi,
        adx=2,
        macd=5.0,
        macd_signal=5.0,
        atr=8.0,
        plus_di=0.0,
        minus_di=0.0,
        bb_middle=290.0,
        bb_upper=310.0,
        bb_lower=270.0,
        ema_20=0.0,
        sma_20=0.0
    )

    analyzer = MomentumAnalyzer()
    result = analyzer.analyze(market_snapshot)

    assert result.strength == expected_strength
    assert result.rsi_value == rsi


@pytest.mark.parametrize(
    "rsi, macd, macd_signal, expected_direction, expected_score",
    [
        (65, 6.0, 5.0, MomentumDirection.BULLISH, 2),
        (35, 4.0, 5.0, MomentumDirection.BEARISH, -2),
        (50, 5.0, 5.0, MomentumDirection.NEUTRAL, 0),
        (65, 4.0, 5.0, MomentumDirection.UNCERTAIN, 0),
        (60, 5.0, 4.0, MomentumDirection.BULLISH, 1),
    ]
)
def test_momentum_direction(
    rsi, macd, macd_signal, expected_direction, expected_score
):
    market_snapshot = MarketSnapshot(
        symbol="CDR",
        instrument_id=1,
        timeframe="1D",
        timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
        volume=1000,
        volume_sma_20=1000.0,
        close=200,
        rsi=rsi,
        adx=30.0,
        macd=macd,
        macd_signal=macd_signal,
        atr=8.0,
        plus_di=20.0,
        minus_di=10.0,
        bb_middle=190.0,
        bb_upper=210.0,
        bb_lower=170.0,
        ema_20=195.0,
        sma_20=190.0
    )

    analyzer = MomentumAnalyzer()
    result = analyzer.analyze(market_snapshot)

    assert result.direction == expected_direction
    assert result.momentum_score == expected_score