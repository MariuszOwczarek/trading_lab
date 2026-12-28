from trading_lab.domain.models.market_snapshot import MarketSnapshot
from trading_lab.domain.models.trend_analysis import TrendAnalysis, TrendDirection, TrendStrength

class TrendAnalyzer:

    def analyze(self, market_snapshot: MarketSnapshot) -> TrendAnalysis:
        direction, bullish_score, bearish_score = self._analyze_direction(market_snapshot)
        strength = self._analyze_strength(market_snapshot)
        adx_value = market_snapshot.adx

        return TrendAnalysis(
            direction=direction,
            strength=strength,
            adx_value=adx_value,
            bullish_score=bullish_score,
            bearish_score=bearish_score
        )


    def _analyze_direction(self, market_snapshot: MarketSnapshot) -> tuple[TrendDirection, int, int]:
        price_trend_bullish = market_snapshot.close > market_snapshot.ema_20 and market_snapshot.close > market_snapshot.sma_20
        momentum_bullish = market_snapshot.macd > 0
        directional_bullish = market_snapshot.plus_di > market_snapshot.minus_di

        price_trend_bearish = market_snapshot.close < market_snapshot.ema_20 and market_snapshot.close < market_snapshot.sma_20
        momentum_bearish = market_snapshot.macd < 0
        directional_bearish = market_snapshot.plus_di < market_snapshot.minus_di

        bullish_score = sum((
            price_trend_bullish,
            momentum_bullish,
            directional_bullish
        ))


        bearish_score = sum((
            price_trend_bearish,
            momentum_bearish,
            directional_bearish
        ))


        if bullish_score > bearish_score:
            return (TrendDirection.BULLISH, bullish_score, bearish_score)
        elif bearish_score > bullish_score:
            return (TrendDirection.BEARISH, bullish_score, bearish_score)
        elif bullish_score == 0 and bearish_score == 0:
            return (TrendDirection.SIDEWAYS, bullish_score, bearish_score)
        else:
            return (TrendDirection.UNCERTAIN, bullish_score, bearish_score)

        
    def _analyze_strength(self, market_snapshot: MarketSnapshot) -> TrendStrength:
        if market_snapshot.adx > 40:
            return TrendStrength.VERY_STRONG
        elif market_snapshot.adx > 25:
            return TrendStrength.STRONG
        elif market_snapshot.adx > 20:
            return TrendStrength.MODERATE
        else:
            return TrendStrength.WEAK
        
