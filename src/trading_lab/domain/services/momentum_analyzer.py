from trading_lab.domain.models.market_snapshot import MarketSnapshot
from trading_lab.domain.models.momentum_analysis import MomentumDirection, MomentumStrength, MomentumAnalysis

class MomentumAnalyzer:

    def analyze(self, market_snapshot: MarketSnapshot) -> MomentumAnalysis:
        direction, momentum_score = self._analyze_direction(market_snapshot)
        strength = self._analyze_strength(market_snapshot)

        return MomentumAnalysis(
            direction=direction,
            strength=strength,
            rsi_value=market_snapshot.rsi,
            macd_value=market_snapshot.macd,
            macd_signal=market_snapshot.macd_signal,
            momentum_score=momentum_score
        )




    def _analyze_rsi(self, market_snapshot: MarketSnapshot) -> int:
        if market_snapshot.rsi > 60:
            return 1
        elif market_snapshot.rsi < 40:
            return -1
        return 0

    def _analyze_macd(self, market_snapshot: MarketSnapshot) -> int:
        if market_snapshot.macd > market_snapshot.macd_signal:
            return 1
        elif market_snapshot.macd < market_snapshot.macd_signal:
            return -1
        return 0

    def _analyze_direction(self, market_snapshot: MarketSnapshot) -> tuple[MomentumDirection, int]:
        rsi_score = self._analyze_rsi(market_snapshot)
        macd_score = self._analyze_macd(market_snapshot)

        score = rsi_score + macd_score

        if score > 0:
            return (MomentumDirection.BULLISH, score)
        elif score < 0:
            return (MomentumDirection.BEARISH, score)
        elif score == 0:
            if rsi_score == 0 and macd_score == 0:
                return (MomentumDirection.NEUTRAL, score)
            else:
                return (MomentumDirection.UNCERTAIN, score)



    def _analyze_rsi_strength(self, market_snapshot: MarketSnapshot) -> MomentumStrength:
        rsi = market_snapshot.rsi

        if 45 <= rsi <= 55:
            return MomentumStrength.WEAK
        elif 35 <= rsi < 45 or 55 < rsi <= 65:
            return MomentumStrength.MODERATE
        return MomentumStrength.STRONG


    def _analyze_macd_strength(self, market_snapshot: MarketSnapshot) -> MomentumStrength:
        difference = abs(market_snapshot.macd - market_snapshot.macd_signal)
        close = market_snapshot.close
        
        if close == 0:
            return MomentumStrength.WEAK
        macd_normalized = (difference / close) * 100

        if macd_normalized < 0.1:
            return MomentumStrength.WEAK
        elif macd_normalized <= 0.3:
            return MomentumStrength.MODERATE
        return MomentumStrength.STRONG

    
    def _analyze_strength(self, market_snapshot: MarketSnapshot) -> MomentumStrength:
        rsi_strength = self._analyze_rsi_strength(market_snapshot)
        macd_strength = self._analyze_macd_strength(market_snapshot)

        if rsi_strength == MomentumStrength.WEAK and macd_strength == MomentumStrength.WEAK:
            return MomentumStrength.WEAK
        elif rsi_strength == MomentumStrength.STRONG and macd_strength == MomentumStrength.STRONG:
            return MomentumStrength.STRONG

        return MomentumStrength.MODERATE

    