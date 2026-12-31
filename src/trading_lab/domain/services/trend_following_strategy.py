from trading_lab.domain.models.market_state import MarketState, MarketRegime
from trading_lab.domain.models.market_snapshot import MarketSnapshot
from trading_lab.domain.models.trend_analysis import TrendAnalysis, TrendDirection
from trading_lab.domain.models.momentum_analysis import MomentumAnalysis, MomentumDirection
from trading_lab.domain.models.volume_analysis import VolumeAnalysis
from trading_lab.domain.models.trading_signal import TradingSignal, SignalType
from trading_lab.domain.models.support_resistance import SupportResistanceLevel, LevelType
from decimal import Decimal


class TrendFollowingStrategy:
    def __init__(self, market_state: MarketState, trend_analysis: TrendAnalysis, momentum_analysis: MomentumAnalysis, volume_analysis: VolumeAnalysis,
                  market_snapshot: MarketSnapshot, support_resistance_levels: list[SupportResistanceLevel]):
        
        if not isinstance(market_state, MarketState):
            raise TypeError("Market State must be MarketState instance")
        
        if not isinstance(trend_analysis, TrendAnalysis):
            raise TypeError("Trend Analysis must be TrendAnalysis instance")

        if not isinstance(momentum_analysis, MomentumAnalysis):
            raise TypeError("Momentum Analysis must be MomentumAnalysis instance")

        if not isinstance(volume_analysis, VolumeAnalysis):
            raise TypeError("Volume Analysis must be VolumeAnalysis instance")

        if not isinstance(market_snapshot, MarketSnapshot):
            raise TypeError("Market Snapshot must be MarketSnapshot instance")


        if support_resistance_levels is None:
            raise TypeError("Support/resistance levels cannot be None")

        if not support_resistance_levels:
            raise ValueError("Support/resistance levels cannot be empty")

        if not all(
            isinstance(level, SupportResistanceLevel)
            for level in support_resistance_levels
        ):
            raise TypeError("All levels must be SupportResistanceLevel instances")


        self.market_state = market_state
        self.trend_analysis = trend_analysis
        self.momentum_analysis = momentum_analysis
        self.volume_analysis = volume_analysis
        self.market_snapshot = market_snapshot
        self.support_resistance_levels = support_resistance_levels



    def generate_signal(self) -> TradingSignal:
        current_price = Decimal(str(self.market_snapshot.close))

        if self.market_state.regime == MarketRegime.UNCERTAIN:
            return TradingSignal(
                symbol=self.market_snapshot.symbol,
                signal_type=SignalType.NO_TRADE,
                timestamp=self.market_snapshot.timestamp,
                price=current_price,
                reason="Market regime is uncertain"
            )

        if self.market_state.regime == MarketRegime.RANGING:
            return TradingSignal(
                symbol=self.market_snapshot.symbol,
                signal_type=SignalType.NO_TRADE,
                timestamp=self.market_snapshot.timestamp,
                price=current_price,
                reason="Market is ranging"
            )

        if (
            self.trend_analysis.direction == TrendDirection.BULLISH
            and self.momentum_analysis.direction == MomentumDirection.BULLISH
        ):
            if self.is_entry_too_close_to_resistance():
                return TradingSignal(
                    symbol=self.market_snapshot.symbol,
                    signal_type=SignalType.NO_TRADE,
                    timestamp=self.market_snapshot.timestamp,
                    price=current_price,
                    reason="Entry too close to resistance"
                )

            return TradingSignal(
                symbol=self.market_snapshot.symbol,
                signal_type=SignalType.BUY,
                timestamp=self.market_snapshot.timestamp,
                price=current_price,
                reason="Bullish trend confirmed by momentum"
            )

        if (
            self.trend_analysis.direction == TrendDirection.BEARISH
            and self.momentum_analysis.direction == MomentumDirection.BEARISH
        ):
            return TradingSignal(
                symbol=self.market_snapshot.symbol,
                signal_type=SignalType.SELL,
                timestamp=self.market_snapshot.timestamp,
                price=current_price,
                reason="Bearish trend confirmed by momentum"
            )

        return TradingSignal(
            symbol=self.market_snapshot.symbol,
            signal_type=SignalType.NO_TRADE,
            timestamp=self.market_snapshot.timestamp,
            price=current_price,
            reason="Trend not confirmed by momentum"
        )

    def get_nearest_resistance(self) -> SupportResistanceLevel | None:
        resistances = [
            level
            for level in self.support_resistance_levels
            if level.level_type == LevelType.RESISTANCE
            and level.price > Decimal(str(self.market_snapshot.close))
        ]

        if not resistances:
            return None

        return min(resistances, key=lambda level: level.price)



    def is_entry_too_close_to_resistance(self) -> bool:
        current_price = Decimal(str(self.market_snapshot.close))
        return any(
            level.level_type == LevelType.RESISTANCE
            and level.price > current_price
            and ((level.price - current_price) / current_price) * 100 <= Decimal("1.0")
            for level in self.support_resistance_levels
        )