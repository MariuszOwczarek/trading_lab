from trading_lab.domain.models.market_snapshot import MarketSnapshot
from trading_lab.domain.services.volatility_analyzer import (
    VolatilityAnalyzer,
    VolatilityAnalysis,
    VolatilityLevel,
)
from datetime import datetime, timezone
import pytest


@pytest.mark.parametrize(
    "atr_percentage, expected_level",
    [
        (0.5, VolatilityLevel.VERY_LOW),
        (1, VolatilityLevel.LOW),
        (1.5, VolatilityLevel.LOW),
        (2, VolatilityLevel.LOW),
        (2.5, VolatilityLevel.NORMAL),
        (3, VolatilityLevel.NORMAL),
        (4, VolatilityLevel.HIGH),
        (5, VolatilityLevel.HIGH),
        (5.1, VolatilityLevel.VERY_HIGH),
    ]
)
def test_volatility_strength(atr_percentage, expected_level):
    market_snapshot = MarketSnapshot(
        symbol="CDR",
        instrument_id=1,
        timeframe="1D",
        timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
        volume=1000,
        volume_sma_20=1000.0,
        close=200,
        rsi=55.0,
        adx=2.0,
        macd=5.0,
        macd_signal=4.0,
        atr=atr_percentage * 2,
        plus_di=0.0,
        minus_di=0.0,
        bb_middle=290.0,
        bb_upper=310.0,
        bb_lower=270.0,
        ema_20=0.0,
        sma_20=0.0
    )

    analyzer = VolatilityAnalyzer()
    result = analyzer.analyze(market_snapshot)

    assert result.level == expected_level
    assert result.atr_percentage == pytest.approx(atr_percentage)


@pytest.mark.parametrize(
    "bb_upper, bb_lower, bb_middle, expected_width",
    [
        (110.0, 90.0, 100.0, 20.0),
        (220.0, 180.0, 200.0, 20.0),
        (0.0, 0.0, 0.0, 0.0),
    ]
)
def test_calculate_bb_width(bb_upper, bb_lower, bb_middle, expected_width):
    market_snapshot = MarketSnapshot(
        symbol="CDR",
        instrument_id=1,
        timeframe="1D",
        timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
        volume=1000,
        volume_sma_20=1000.0,
        close=200.0,
        rsi=55.0,
        adx=2.0,
        macd=5.0,
        macd_signal=4.0,
        atr=8.0,
        plus_di=0.0,
        minus_di=0.0,
        bb_middle=bb_middle,
        bb_upper=bb_upper,
        bb_lower=bb_lower,
        ema_20=0.0,
        sma_20=0.0
    )

    analyzer = VolatilityAnalyzer()
    result = analyzer._calculate_bb_width(market_snapshot)

    assert result == pytest.approx(expected_width)



@pytest.mark.parametrize(
    "close, bb_upper, bb_lower, expected_position",
    [
        (100.0, 110.0, 90.0, 0.5),
        (90.0, 110.0, 90.0, 0.0),
        (110.0, 110.0, 90.0, 1.0),
        (80.0, 110.0, 90.0, -0.5),
        (120.0, 110.0, 90.0, 1.5),
        (100.0, 100.0, 100.0, 0.0),
    ]
)
def test_calculate_bb_position(
    close,
    bb_upper,
    bb_lower,
    expected_position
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
        adx=25.0,
        macd=5.0,
        macd_signal=4.0,
        atr=8.0,
        plus_di=20.0,
        minus_di=15.0,
        bb_middle=(bb_upper + bb_lower) / 2,
        bb_upper=bb_upper,
        bb_lower=bb_lower,
        ema_20=100.0,
        sma_20=100.0
    )

    analyzer = VolatilityAnalyzer()

    result = analyzer._calculate_bb_position(market_snapshot)

    assert result == pytest.approx(expected_position)




    def test_analyze_returns_complete_volatility_analysis():
        market_snapshot = MarketSnapshot(
            symbol="CDR",
            instrument_id=1,
            timeframe="1D",
            timestamp=datetime(2026, 12, 29, tzinfo=timezone.utc),
            volume=1000,
            volume_sma_20=1000.0,
            close=100.0,
            rsi=55.0,
            adx=25.0,
            macd=5.0,
            macd_signal=4.0,
            atr=2.0,
            plus_di=20.0,
            minus_di=15.0,
            bb_middle=100.0,
            bb_upper=110.0,
            bb_lower=90.0,
            ema_20=100.0,
            sma_20=100.0
        )

        analyzer = VolatilityAnalyzer()

        result = analyzer.analyze(market_snapshot)

        assert isinstance(result, VolatilityAnalysis)
        assert result.atr_value == pytest.approx(2.0)
        assert result.atr_percentage == pytest.approx(2.0)
        assert result.bb_width == pytest.approx(20.0)
        assert result.bb_position == pytest.approx(0.5)
        assert result.level == VolatilityLevel.LOW