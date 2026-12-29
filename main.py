
from decimal import Decimal

from trading_lab.config.settings import api_key

# Domain services
from trading_lab.domain.services.feature_engineering import FeatureEngineering
from trading_lab.domain.services.market_snapshot_builder import MarketSnapshotBuilder
from trading_lab.domain.services.trend_analyzer import TrendAnalyzer
from trading_lab.domain.services.volume_analyzer import VolumeAnalyzer
from trading_lab.domain.services.volatility_analyzer import VolatilityAnalyzer
from trading_lab.domain.services.momentum_analyzer import MomentumAnalyzer
from trading_lab.domain.services.market_structure_analyzer import MarketStructureAnalyzer
from trading_lab.domain.services.market_state_builder import MarketStateBuilder
from trading_lab.domain.services.trend_following_strategy import TrendFollowingStrategy
from trading_lab.domain.services.risk_manager import RiskManager

# Infrastructure
from trading_lab.infrastructure.http_client.client import HTTPClient
from trading_lab.infrastructure.market_data.datacedar.client import DataCedarClient
from trading_lab.infrastructure.market_data.datacedar.mapper import DataCedarMapper
from trading_lab.infrastructure.services.candle_validator import CandleValidator
from trading_lab.infrastructure.persistence.sqlite.connection import SQLiteConnection
from trading_lab.infrastructure.persistence.sqlite.database_initializer import DatabaseInitializer
from trading_lab.infrastructure.persistence.sqlite.repositories.candle_repository import CandleRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.instrument_repository import InstrumentRepository


def load_market_data():
    mapper = DataCedarMapper()

    with HTTPClient() as http_client:
        client = DataCedarClient(
            api_key=api_key,
            http_client=http_client,
            mapper=mapper
        )

        candles = client.get_bars("gpw:CDR", "1D")

    validator = CandleValidator(candles)
    report = validator.run_validation()

    candles = report["analysis_candles"]

    if not candles:
        raise ValueError("No valid candles available for analysis.")

    with SQLiteConnection("data/trading.db") as db:
        connection = db.connection

        initializer = DatabaseInitializer(connection)
        initializer.create_tables()

        instrument_repository = InstrumentRepository(connection)

        instrument_id = instrument_repository.save_instrument(
            "CDR",
            "CD PROJEKT",
            "GPW",
            "PLN",
            "Information Technology"
        )

        candle_repository = CandleRepository(connection)

        candle_repository.save_candles(
            instrument_id=instrument_id,
            candles=candles,
            timeframe="1D"
        )

        candles = candle_repository.get_candles(
            instrument_id,
            "1D"
        )

    return candles, instrument_id


def run_market_analysis(candles, instrument_id):

    feature_engineering = FeatureEngineering(candles)
    _, analysis_df = feature_engineering.build()

    snapshot_builder = MarketSnapshotBuilder()

    market_snapshot = snapshot_builder.build(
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

    market_structure_analysis = (
        market_structure_analyzer.build_analysis(sorted_swings)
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
        market_state
    )


def generate_trading_signal(
    market_state,
    trend_analysis,
    momentum_analysis,
    volume_analysis,
    market_snapshot
):
    strategy = TrendFollowingStrategy(
        market_state=market_state,
        trend_analysis=trend_analysis,
        momentum_analysis=momentum_analysis,
        volume_analysis=volume_analysis,
        market_snapshot=market_snapshot
    )

    return strategy.generate_signal()


def assess_risk(signal, market_snapshot):

    risk_manager = RiskManager(
        capital=Decimal("10000"),
        risk_percentage=Decimal("1")
    )

    return risk_manager.assess_risk(
        signal=signal,
        atr=Decimal(str(market_snapshot.atr))
    )


def main():

    candles, instrument_id = load_market_data()

    (
        market_snapshot,
        trend_analysis,
        momentum_analysis,
        volume_analysis,
        market_state
    ) = run_market_analysis(candles, instrument_id)

    print(f"Market Regime: {market_state.regime.name}")
    print(f"Analysis Timestamp: {market_state.timestamp}")

    signal = generate_trading_signal(
        market_state,
        trend_analysis,
        momentum_analysis,
        volume_analysis,
        market_snapshot
    )

    print("\n========== TRADING SIGNAL ==========")
    print(f"Symbol: {signal.symbol}")
    print(f"Signal: {signal.signal_type.name}")
    print(f"Price: {signal.price}")
    print(f"Timestamp: {signal.timestamp}")
    print(f"Reason: {signal.reason}")
    print("====================================")

    risk_assessment = assess_risk(signal, market_snapshot)

    print("\n========== RISK ASSESSMENT ==========")
    print(f"Approved: {risk_assessment.approved}")
    print(f"Risk Amount: {risk_assessment.risk_amount} PLN")
    print(f"Position Size: {risk_assessment.position_size} shares")
    print(f"Stop Loss: {risk_assessment.stop_loss} PLN")
    print(f"Reason: {risk_assessment.reason}")
    print("======================================")


if __name__ == "__main__":
    main()
