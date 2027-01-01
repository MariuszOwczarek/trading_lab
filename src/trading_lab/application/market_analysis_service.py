
from decimal import Decimal

from trading_lab.domain.services.feature_engineering import FeatureEngineering
from trading_lab.domain.services.market_snapshot_builder import MarketSnapshotBuilder
from trading_lab.domain.services.trend_analyzer import TrendAnalyzer
from trading_lab.domain.services.volume_analyzer import VolumeAnalyzer
from trading_lab.domain.services.volatility_analyzer import VolatilityAnalyzer
from trading_lab.domain.services.momentum_analyzer import MomentumAnalyzer
from trading_lab.domain.services.market_structure_analyzer import MarketStructureAnalyzer
from trading_lab.domain.services.market_state_builder import MarketStateBuilder
from trading_lab.domain.services.trend_following_strategy import TrendFollowingStrategy
from trading_lab.domain.services.support_resistance_analyzer import (
    SupportResistanceAnalyzer
)

from trading_lab.infrastructure.http_client.client import HTTPClient
from trading_lab.infrastructure.market_data.datacedar.client import DataCedarClient
from trading_lab.infrastructure.market_data.datacedar.mapper import DataCedarMapper
from trading_lab.infrastructure.services.candle_validator import CandleValidator
from trading_lab.infrastructure.market_data.json_provider.mapper import JsonMarketDataMapper
from trading_lab.infrastructure.market_data.json_provider.client import JsonMarketDataClient

from trading_lab.infrastructure.persistence.sqlite.repositories.instrument_repository import InstrumentRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.candle_repository import CandleRepository
from trading_lab.config.settings import (
    api_key,
    RISK_PERCENTAGE,
    MARKET_DATA_SOURCE,
    MARKET_SYMBOL,
    MARKET_TIMEFRAME
)

from pathlib import Path



class MarketAnalysisService:

    def __init__(self, connection, risk_manager_factory):
        self.connection = connection
        self.risk_manager_factory = risk_manager_factory

    def load_market_data(self, source=MARKET_DATA_SOURCE, symbol=MARKET_SYMBOL, timeframe=MARKET_TIMEFRAME):
        
        if source == "json":            
            path = Path("data/json/test_data_2026.json")
            client = JsonMarketDataClient(path=path)
            raw_data = client.get_data_from_json()
            mapper = JsonMarketDataMapper(raw_data=raw_data)
            candles = mapper.map_data_to_candles(symbol, timeframe)

        elif source == "datacedar":
            mapper = DataCedarMapper()

            with HTTPClient() as http_client:
                client = DataCedarClient(
                    api_key=api_key,
                    http_client=http_client,
                    mapper=mapper
                )

                candles = client.get_bars(symbol, timeframe)
        
        else:
            raise ValueError(f"Unsupported market data source: {source}")
            

        validator = CandleValidator(candles)
        report = validator.run_validation()
        candles = report["analysis_candles"]

        if not candles:
            raise ValueError("No valid candles available for analysis.")


        instrument_repository = InstrumentRepository(self.connection)

        exchange, ticker = symbol.split(":")
        instrument_id = instrument_repository.save_instrument(
            ticker.upper(),
            "CD PROJEKT",
            exchange.upper(),
            "PLN",
            "Information Technology"
        )

        candle_repository = CandleRepository(self.connection)

        candle_repository.save_candles(
            instrument_id=instrument_id,
            candles=candles,
            timeframe=timeframe
        )

        candles = candle_repository.get_candles(
            instrument_id,
            timeframe
        )


        return candles, instrument_id

    def analyze_market(self, candles, instrument_id):

        feature_engineering = FeatureEngineering(candles)
        _, analysis_df = feature_engineering.build()

        last = analysis_df.iloc[-1]
        
        market_snapshot = MarketSnapshotBuilder().build(
            latest=analysis_df.iloc[-1],
            instrument_id=instrument_id,
            timeframe="1D"
        )

        trend_analysis = TrendAnalyzer().analyze(market_snapshot)
        volume_analysis = VolumeAnalyzer().analyze(market_snapshot)
        volatility_analysis = VolatilityAnalyzer().analyze(market_snapshot)
        momentum_analysis = MomentumAnalyzer().analyze(market_snapshot)

        market_structure_analyzer = MarketStructureAnalyzer(lookback=2)

        sorted_swings = market_structure_analyzer.analyze(candles)

        as_of = candles[-1].timestamp

        market_structure_analysis = (
            market_structure_analyzer.build_analysis(
                sorted_swings=sorted_swings,
                as_of=as_of
            )
        )

        # SUPPORT & RESISTANCE
        support_resistance_analyzer = SupportResistanceAnalyzer(
            tolerance_percentage=1.0
        )

        support_resistance_levels = (
            support_resistance_analyzer.build_levels(
                market_structure_analysis.swings
            )
        )

        market_state_builder = MarketStateBuilder(
            trend_analysis=trend_analysis,
            momentum_analysis=momentum_analysis,
            volatility_analysis=volatility_analysis,
            market_structure_analysis=market_structure_analysis,
            market_snapshot=market_snapshot
        )

        market_state = market_state_builder.build()

        return (
            market_snapshot,
            trend_analysis,
            momentum_analysis,
            volume_analysis,
            volatility_analysis,
            market_structure_analysis,
            support_resistance_levels,
            market_state
        )

    def generate_signal(
        self,
        market_state,
        trend_analysis,
        momentum_analysis,
        volume_analysis,
        market_snapshot,
        support_resistance_levels
    ):

        strategy = TrendFollowingStrategy(
            market_state=market_state,
            trend_analysis=trend_analysis,
            momentum_analysis=momentum_analysis,
            volume_analysis=volume_analysis,
            market_snapshot=market_snapshot,
            support_resistance_levels=support_resistance_levels
        )

        return strategy.generate_signal()


    def assess_risk(self, signal, market_snapshot, portfolio):

        capital = portfolio.calculate_equity({
            signal.symbol: Decimal(str(market_snapshot.close))
        })

        risk_manager = self.risk_manager_factory(
            capital=capital,
            risk_percentage=RISK_PERCENTAGE
        )

        return risk_manager.assess_risk(
            signal=signal,
            atr=Decimal(str(market_snapshot.atr))
        )
