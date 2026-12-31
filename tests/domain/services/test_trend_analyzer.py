from trading_lab.domain.models.market_snapshot import MarketSnapshot
from trading_lab.domain.services.trend_analyzer import TrendAnalyzer, TrendDirection, TrendStrength
from datetime import datetime, timezone
from decimal import Decimal
import pytest


@pytest.mark.parametrize(
    "close, ema_20, sma_20, macd, plus_di, minus_di, expected_direction, expected_bullish, expected_bearish",
    [
        (310.0, 300.0, 305.0, 5.0, 25.0, 10.0,
         TrendDirection.BULLISH, 3, 0),

        (290.0, 300.0, 305.0, -5.0, 10.0, 25.0,
         TrendDirection.BEARISH, 0, 3),

        (302.0, 300.0, 305.0, 0.0, 15.0, 15.0,
         TrendDirection.SIDEWAYS, 0, 0),

        (310.0, 300.0, 305.0, 5.0, 10.0, 25.0,
         TrendDirection.BULLISH, 2, 1),
    ]
)
def test_market_snapshot_analyze(
    close, ema_20, sma_20, macd, plus_di, minus_di,
    expected_direction, expected_bullish, expected_bearish
):

    market_snapshot = MarketSnapshot(
    symbol="CDR",
    instrument_id=1,
    timeframe="1D",
    timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
    volume=1000,
    volume_sma_20=1000.0,
    close=close,
    rsi=55.0,
    adx=30.0,
    macd=macd,
    macd_signal=4.0,
    atr=8.0,
    plus_di=plus_di,
    minus_di=minus_di,
    bb_middle=290.0,
    bb_upper=310.0,
    bb_lower=270.0,
    ema_20=ema_20,
    sma_20=sma_20
)

    analyzer = TrendAnalyzer()
    result = analyzer.analyze(market_snapshot)

    assert result.direction == expected_direction
    assert result.bullish_score == expected_bullish
    assert result.bearish_score == expected_bearish


@pytest.mark.parametrize(
    "adx, expected_strength",
    [
        (20, TrendStrength.WEAK),
        (25, TrendStrength.MODERATE),
        (40, TrendStrength.STRONG),
        (40.1, TrendStrength.VERY_STRONG),
        
    ]
)
def test_trend_strength(adx, expected_strength):
    market_snapshot = MarketSnapshot(
        symbol="CDR",
        instrument_id=1,
        timeframe="1D",
        timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
        volume=1000,
        volume_sma_20=1000.0,
        close=200,
        rsi=55.0,
        adx=adx,
        macd=5.0,
        macd_signal=4.0,
        atr=8.0,
        plus_di=0.0,
        minus_di=0.0,
        bb_middle=290.0,
        bb_upper=310.0,
        bb_lower=270.0,
        ema_20=0.0,
        sma_20=0.0
    )

    analyzer = TrendAnalyzer()
    result = analyzer.analyze(market_snapshot)

    assert result.strength == expected_strength
    assert result.adx_value == adx
