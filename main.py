from decimal import Decimal
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from copy import deepcopy

# CONFIG
from trading_lab.config.settings import (
    api_key,
    INITIAL_CAPITAL,
    RISK_PERCENTAGE
)

# DOMAIN MODELS
from trading_lab.domain.models.order import (
    Order,
    OrderSide,
    OrderStatus
)
from trading_lab.domain.models.portfolio import Portfolio
from trading_lab.domain.models.trading_signal import SignalType

# DOMAIN SERVICES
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
from trading_lab.domain.services.execution_engine import ExecutionEngine
from trading_lab.domain.services.performance_analyzer import PerformanceAnalyzer
from trading_lab.domain.services.portfolio_snapshot_builder import PortfolioSnapshotBuilder

# INFRASTRUCTURE - HTTP
from trading_lab.infrastructure.http_client.client import HTTPClient

# INFRASTRUCTURE - MARKET DATA
from trading_lab.infrastructure.market_data.datacedar.client import DataCedarClient
from trading_lab.infrastructure.market_data.datacedar.mapper import DataCedarMapper

# INFRASTRUCTURE - VALIDATION
from trading_lab.infrastructure.services.candle_validator import CandleValidator

# INFRASTRUCTURE - DATABASE
from trading_lab.infrastructure.persistence.sqlite.connection import SQLiteConnection
from trading_lab.infrastructure.persistence.sqlite.database_initializer import DatabaseInitializer

# INFRASTRUCTURE - REPOSITORIES
from trading_lab.infrastructure.persistence.sqlite.repositories.candle_repository import CandleRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.instrument_repository import InstrumentRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.order_repository import OrderRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.execution_repository import ExecutionRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.portfolio_repository import PortfolioRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.position_repository import PositionRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.portfolio_snapshot_repository import PortfolioSnapshotRepository






def load_market_data(connection):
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

    print("\n========== TREND DIAGNOSTICS ==========")
    print(f"Direction: {trend_analysis.direction}")
    print(f"Strength: {trend_analysis.strength}")
    print(f"Bullish score: {trend_analysis.bullish_score}")
    print(f"Bearish score: {trend_analysis.bearish_score}")
    print(f"ADX: {trend_analysis.adx_value}")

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

def assess_risk(signal, market_snapshot, portfolio):

    risk_manager = RiskManager(
        capital=portfolio.calculate_equity({
            signal.symbol: market_snapshot.close
        }),
        risk_percentage=RISK_PERCENTAGE
    )

    return risk_manager.assess_risk(
        signal=signal,
        atr=Decimal(str(market_snapshot.atr))
    )

def validate_pending_order(order, signal, risk_assessment, portfolio):

    if order.side == OrderSide.BUY:

        if signal.signal_type == SignalType.SELL:
            return False, "BUY order invalidated by SELL signal"

        if signal.signal_type != SignalType.BUY:
            return None, "BUY order waiting for BUY signal"

        if not risk_assessment.approved:
            return None, "Risk assessment not approved"

        return True, "BUY order approved"

    if order.side == OrderSide.SELL:

        if order.symbol not in portfolio.positions:
            return False, "Position no longer exists"

        if signal.signal_type != SignalType.SELL:
            return None, "SELL order waiting for SELL signal"

        return True, "SELL order approved"

    return False, "Unsupported order side"

def main():

    with SQLiteConnection("data/trading.db") as db:
        connection = db.connection

        # DATABASE
        initializer = DatabaseInitializer(connection)
        initializer.create_tables()

        # REPOSITORIES
        order_repository = OrderRepository(connection)
        execution_repository = ExecutionRepository(connection)
        portfolio_repository = PortfolioRepository(connection)
        position_repository = PositionRepository(connection)
        candle_repository = CandleRepository(connection)
        portfolio_snapshot_repository = PortfolioSnapshotRepository(connection)

        # MARKET DATA
        candles, instrument_id = load_market_data(connection)

        # PORTFOLIO
        portfolio = portfolio_repository.get_portfolio()

        if portfolio is None:
            portfolio = Portfolio(
                initial_capital=INITIAL_CAPITAL,
                cash=INITIAL_CAPITAL,
                positions={},
                realized_pnl=Decimal("0")
            )

            portfolio_repository.save_portfolio(portfolio)
            connection.commit()

        portfolio.positions = position_repository.get_positions()

        # MARKET ANALYSIS
        (
            market_snapshot,
            trend_analysis,
            momentum_analysis,
            volume_analysis,
            market_state
        ) = run_market_analysis(candles, instrument_id)

        print(f"Market Regime: {market_state.regime.name}")
        print(f"Analysis Timestamp: {market_state.timestamp}")

        # TRADING SIGNAL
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
        print(f"Reason: {signal.reason}")
        print("====================================")

        # RISK ASSESSMENT
        risk_assessment = assess_risk(
            signal,
            market_snapshot,
            portfolio
        )

        print("\n========== RISK ASSESSMENT ==========")
        print(f"Approved: {risk_assessment.approved}")
        print(f"Risk Amount: {risk_assessment.risk_amount} PLN")
        print(f"Position Size: {risk_assessment.position_size}")
        print(f"Stop Loss: {risk_assessment.stop_loss}")
        print(f"Reason: {risk_assessment.reason}")
        print("=====================================")

        # PAPER TRADING
        execution_engine = ExecutionEngine()

        # PENDING ORDERS
        pending_orders = order_repository.get_pending_orders()

        print("\n========== PENDING ORDERS ==========")

        for pending_order in pending_orders:

            max_pending_sessions = 5

            sessions_elapsed = sum(
                1 for candle in candles
                if candle.timestamp >
                pending_order.created_at.astimezone(timezone.utc)
            )

            print(
                f"Order {pending_order.order_id}: "
                f"Elapsed sessions = {sessions_elapsed}"
            )

            # EXPIRE ORDER
            if sessions_elapsed >= max_pending_sessions:

                try:

                    order_repository.update_status(
                        pending_order.order_id,
                        OrderStatus.CANCELLED
                    )

                    connection.commit()

                    print(
                        f"Order {pending_order.order_id}: "
                        f"CANCELLED - expired"
                    )

                except Exception:
                    connection.rollback()
                    raise 
                
                continue

            # VALIDATE ORDER
            is_valid, reason = validate_pending_order(
                order=pending_order,
                signal=signal,
                risk_assessment=risk_assessment,
                portfolio=portfolio
            )

            print(
                f"Order {pending_order.order_id}: "
                f"{is_valid} - {reason}"
            )

            if is_valid is False:

                try:
                    order_repository.update_status(
                        pending_order.order_id,
                        OrderStatus.CANCELLED
                    )

                    connection.commit()

                    print(
                        f"Order {pending_order.order_id}: "
                        f"CANCELLED - invalidated"
                    )

                except Exception:
                    connection.rollback()
                    raise

                continue

            if is_valid is None:
                continue

            # FIND NEXT CANDLE
            next_candle = candle_repository.get_next_candle(
                instrument_id=instrument_id,
                timeframe="1D",
                after=pending_order.created_at
            )

            if next_candle is None:

                print(
                    f"Order {pending_order.order_id}: "
                    f"waiting for next candle"
                )

                continue

            # EXECUTION
            execution_price = next_candle.open

            print(
                f"Order {pending_order.order_id}: "
                f"execution price = {execution_price}"
            )

            working_portfolio = deepcopy(portfolio)

            execution = execution_engine.execute(
                order=pending_order,
                portfolio=working_portfolio,
                execution_price=execution_price
            )

            if execution is None:

                try:

                    order_repository.update_status(
                        pending_order.order_id,
                        OrderStatus.REJECTED
                    )

                    connection.commit()

                    print(
                        f"Order {pending_order.order_id}: "
                        f"REJECTED"
                    )

                except Exception:
                    connection.rollback()
                    raise

                continue

            # SAVE EXECUTION
            try:
                execution_repository.save_execution(execution)

                order_repository.update_status(
                    pending_order.order_id,
                    OrderStatus.FILLED
                )

                portfolio_repository.save_portfolio(working_portfolio)
                position_repository.save_positions(working_portfolio.positions)

                connection.commit()

                portfolio = working_portfolio

            except Exception:
                connection.rollback()
                raise

            print("Execution saved:", execution)

        # GENERATE NEW ORDER
        existing_pending_orders = order_repository.get_pending_orders()

        has_pending_order = any(
            pending_order.symbol == signal.symbol
            for pending_order in existing_pending_orders
        )

        order = None

        if not has_pending_order:

            if (
                signal.signal_type == SignalType.BUY
                and risk_assessment.approved
                and risk_assessment.position_size > 0
            ):

                cursor = connection.execute(
                    "SELECT COALESCE(MAX(order_id), 0) + 1 FROM orders"
                )

                order_id = cursor.fetchone()[0]

                order = Order(
                    order_id=order_id,
                    symbol=signal.symbol,
                    side=OrderSide.BUY,
                    quantity=risk_assessment.position_size,
                    created_at=datetime.now(
                        ZoneInfo("Europe/Warsaw")
                    ),
                    status=OrderStatus.PENDING
                )

            elif (
                signal.signal_type == SignalType.SELL
                and signal.symbol in portfolio.positions
            ):

                cursor = connection.execute(
                    "SELECT COALESCE(MAX(order_id), 0) + 1 FROM orders"
                )

                order_id = cursor.fetchone()[0]

                position = portfolio.positions[signal.symbol]

                order = Order(
                    order_id=order_id,
                    symbol=signal.symbol,
                    side=OrderSide.SELL,
                    quantity=position.quantity,
                    created_at=datetime.now(
                        ZoneInfo("Europe/Warsaw")
                    ),
                    status=OrderStatus.PENDING
                )

        # SAVE NEW ORDER
        if order is not None:

            try:

                order_repository.save_order(order)
                connection.commit()
                
                print("\nNew order saved:", order)

            except Exception:
                connection.rollback()
                raise

        else:

            print("\nNo new order generated.")

        # EXECUTION HISTORY
        print("\n========== EXECUTION HISTORY ==========")

        for pending_or_recent_order in order_repository.get_pending_orders():

            executions = (
                execution_repository.get_executions_by_order_id(
                    pending_or_recent_order.order_id
                )
            )

            for item in executions:
                print(item)

        # PERFORMANCE
        market_prices = {
            signal.symbol: Decimal(str(market_snapshot.close))
        }

        performance_analyzer = PerformanceAnalyzer(portfolio)

        result = performance_analyzer.get_performance_summary(
            market_prices
        )

        print("\n========== PAPER TRADING ==========")
        print(f"Cash: {portfolio.cash}")
        print(f"Positions: {portfolio.positions}")  
        print(f"Performance: {result}")
        print("===================================")



        snapshot_builder = PortfolioSnapshotBuilder()

        portfolio_snapshot = snapshot_builder.build(
            portfolio=portfolio,
            market_prices=market_prices,
            timestamp=datetime.now(timezone.utc)
        )

        try:
            portfolio_snapshot_repository.save_snapshot(portfolio_snapshot)
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        latest_snapshot = portfolio_snapshot_repository.get_latest_snapshot()
        print("Latest snapshot:", latest_snapshot)

        print("\n========== PORTFOLIO SNAPSHOT ==========")
        print(f"Timestamp: {portfolio_snapshot.timestamp}")
        print(f"Cash: {portfolio_snapshot.cash}")
        print(f"Positions Value: {portfolio_snapshot.positions_value}")
        print(f"Equity: {portfolio_snapshot.equity}")
        print(f"Realized PnL: {portfolio_snapshot.realized_pnl}")
        print(f"Unrealized PnL: {portfolio_snapshot.unrealized_pnl}")
        print("========================================")


if __name__ == "__main__":
    main()
