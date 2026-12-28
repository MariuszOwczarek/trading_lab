
from trading_lab.domain.models.market_snapshot import MarketSnapshot
from trading_lab.domain.models.volatility_analysis import (
    VolatilityAnalysis,
    VolatilityLevel,
)


class VolatilityAnalyzer:

    def analyze(self, market_snapshot: MarketSnapshot) -> VolatilityAnalysis:
        atr = market_snapshot.atr
        atr_percentage = self._calculate_atr_percentage(market_snapshot)
        level = self._classify_atr(atr_percentage)
        bb_width = self._calculate_bb_width(market_snapshot)
        bb_position = self._calculate_bb_position(market_snapshot)

        return VolatilityAnalysis(
            level=level,
            atr_value=atr,
            atr_percentage=atr_percentage,
            bb_width=bb_width,
            bb_position=bb_position
        )

    def _calculate_bb_width(self, market_snapshot: MarketSnapshot) -> float:
        bb_upper = market_snapshot.bb_upper
        bb_lower = market_snapshot.bb_lower
        bb_middle = market_snapshot.bb_middle

        if bb_middle == 0:
            return 0.0

        bb_width = ((bb_upper - bb_lower) / bb_middle) * 100
        return bb_width

    def _calculate_bb_position(self, market_snapshot: MarketSnapshot) -> float:
        close = market_snapshot.close
        bb_upper = market_snapshot.bb_upper
        bb_lower = market_snapshot.bb_lower

        if bb_upper == bb_lower:
            return 0.0
        
        bb_position = (close - bb_lower) / (bb_upper - bb_lower)
        return bb_position

    def _calculate_atr_percentage(self, market_snapshot: MarketSnapshot) -> float:
        close = market_snapshot.close
        atr = market_snapshot.atr

        if close == 0:
            return 0.0
        
        atr_pct = (atr / close) * 100
        return atr_pct

    def _classify_atr(self, atr_percentage: float) -> VolatilityLevel:
        
        if atr_percentage < 1:
            return VolatilityLevel.VERY_LOW
        elif atr_percentage <= 2:
            return VolatilityLevel.LOW
        elif atr_percentage <= 3:
            return VolatilityLevel.NORMAL
        elif atr_percentage <= 5:
            return VolatilityLevel.HIGH
        return  VolatilityLevel.VERY_HIGH