from trading_lab.domain.models.market_state import MarketRegime, MarketState
from trading_lab.domain.models.trend_analysis import TrendAnalysis, TrendDirection
from trading_lab.domain.models.momentum_analysis import MomentumAnalysis
from trading_lab.domain.models.volatility_analysis import VolatilityAnalysis
from trading_lab.domain.models.market_structure_analysis import MarketStructureAnalysis, MarketStructureDirection
from trading_lab.domain.models.market_snapshot import MarketSnapshot


class MarketStateBuilder:
    def __init__(self, trend_analysis: TrendAnalysis, momentum_analysis: MomentumAnalysis, volatility_analysis: VolatilityAnalysis, 
                 market_structure_analysis: MarketStructureAnalysis, market_snapshot: MarketSnapshot):

        if not isinstance(trend_analysis, TrendAnalysis):
            raise TypeError("Trend Analysis must be a TrendAnalysis instance")
        
        if not isinstance(momentum_analysis, MomentumAnalysis):
            raise TypeError("Momentum Analysis must be a MomentumAnalysis instance")

        if not isinstance(volatility_analysis, VolatilityAnalysis):
            raise TypeError("Volatility Analysis must be a VolatilityAnalysis instance")

        if not isinstance(market_structure_analysis, MarketStructureAnalysis):
            raise TypeError("Market Structure Analysis must be a MarketStructureAnalysis instance")

        if not isinstance(market_snapshot, MarketSnapshot):
            raise TypeError("Market Snapshot must be a MarketSnapshot instance")
        
        
        self.trend_analysis = trend_analysis
        self.momentum_analysis = momentum_analysis
        self.volatility_analysis = volatility_analysis
        self.market_structure_analysis = market_structure_analysis
        self.market_snapshot = market_snapshot
    

    def determine_regime(self) -> MarketRegime:
        if (self.trend_analysis.direction == TrendDirection.BULLISH and self.market_structure_analysis.direction == MarketStructureDirection.BULLISH):
            return MarketRegime.TRENDING

        if (self.trend_analysis.direction == TrendDirection.BEARISH and self.market_structure_analysis.direction == MarketStructureDirection.BEARISH):
            return MarketRegime.TRENDING

        if (self.trend_analysis.direction == TrendDirection.SIDEWAYS and self.market_structure_analysis.direction == MarketStructureDirection.SIDEWAYS):
            return MarketRegime.RANGING
        return MarketRegime.UNCERTAIN


    def build(self) -> MarketState:
        regime = self.determine_regime()
        timestamp = self.market_snapshot.timestamp
        return MarketState(regime=regime, timestamp=timestamp)