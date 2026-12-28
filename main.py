from trading_lab.config.settings import api_key
from trading_lab.infrastructure.http_client.client import HTTPClient
from trading_lab.infrastructure.market_data.datacedar.client import DataCedarClient
from trading_lab.infrastructure.market_data.datacedar.mapper import DataCedarMapper
from trading_lab.infrastructure.services.candle_validator import CandleValidator
from trading_lab.infrastructure.persistence.sqlite.connection import SQLiteConnection
from trading_lab.infrastructure.persistence.sqlite.database_initializer import DatabaseInitializer
from trading_lab.infrastructure.persistence.sqlite.repositories.candle_repository import CandleRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.instrument_repository import InstrumentRepository
from trading_lab.domain.services.feature_engineering import FeatureEngineering
from trading_lab.domain.services.market_snapshot_builder import MarketSnapshotBuilder
from trading_lab.domain.services.trend_analyzer import TrendAnalyzer
from trading_lab.domain.services.volume_analyzer import VolumeAnalyzer
from trading_lab.domain.services.volatility_analyzer import VolatilityAnalyzer
from trading_lab.domain.services.momentum_analyzer import MomentumAnalyzer
from trading_lab.domain.services.market_structure_analyzer import MarketStructureAnalyzer
from trading_lab.domain.services.support_resistance_analyzer import SupportResistanceAnalyzer


mapper = DataCedarMapper()

with HTTPClient() as http_client:

    client = DataCedarClient(
        api_key=api_key, 
        http_client=http_client,
        mapper=mapper
    )

    candles = client.get_bars("gpw:CDR", "1D")
    candle_validator = CandleValidator(candles)
    report = candle_validator.run_validation()

    
    candles = report["analysis_candles"]
    if not candles:
        raise ValueError("No valid candles available for analysis.")


    with SQLiteConnection("data/trading.db") as db:
        connection = db.connection
        initializer = DatabaseInitializer(connection)
        initializer.create_tables()

        instrument = InstrumentRepository(connection)
        instrument_id = instrument.save_instrument("CDR", "CD PROJEKT", "GPW", "PLN", "Information Technology")

        candle_rep = CandleRepository(connection)
        candle_rep.save_candles(
            instrument_id=instrument_id, 
            candles=candles,
            timeframe="1D" 
        )

        candles = candle_rep.get_candles(instrument_id, "1D")
        feature_engineering = FeatureEngineering(candles)
        calculation_df, analysis_df = feature_engineering.build()

        snapshot_builder = MarketSnapshotBuilder()
        market_snapshot = snapshot_builder.build(
            latest=analysis_df.iloc[-1],
            instrument_id=instrument_id,
            timeframe="1D"
        )

        # testowanie Analyzerow
        trend_analyzer = TrendAnalyzer()
        trend_analysis = trend_analyzer.analyze(market_snapshot)
        #print(trend_analysis)

        volume_analyzer = VolumeAnalyzer()
        volume_analysis = volume_analyzer.analyze(market_snapshot)
        #print(volume_analysis)

        volatility_analyzer = VolatilityAnalyzer()
        volatility_analysis = volatility_analyzer.analyze(market_snapshot)
        #print(volatility_analysis)

        momentum_analyzer = MomentumAnalyzer()
        momentum_analysis = momentum_analyzer.analyze(market_snapshot)
        #print(momentum_analysis)


        # Market analyzer
        analyzer = MarketStructureAnalyzer(lookback=2)
        sorted_swings = analyzer.analyze(candles)
        latest_swings = analyzer.get_latest_swings(sorted_swings)
        direction = analyzer.determine_direction(sorted_swings)
        build_analysis = analyzer.build_analysis(sorted_swings)

        support_resistance_analyzer = SupportResistanceAnalyzer(tolerance_percentage=1.0)
        levels = support_resistance_analyzer.build_levels(sorted_swings)

        for level in levels:
            print(level)
