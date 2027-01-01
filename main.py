
from decimal import Decimal

from trading_lab.config.settings import INITIAL_CAPITAL

from trading_lab.domain.models.portfolio import Portfolio
from trading_lab.domain.services.risk_manager import RiskManager

from trading_lab.infrastructure.persistence.sqlite.connection import SQLiteConnection
from trading_lab.infrastructure.persistence.sqlite.database_initializer import DatabaseInitializer

from trading_lab.infrastructure.persistence.sqlite.repositories.order_repository import OrderRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.execution_repository import ExecutionRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.portfolio_repository import PortfolioRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.position_repository import PositionRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.candle_repository import CandleRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.portfolio_snapshot_repository import PortfolioSnapshotRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.decision_repository import DecisionRepository

from trading_lab.application.market_analysis_service import MarketAnalysisService
from trading_lab.application.order_service import OrderService
from trading_lab.application.portfolio_service import PortfolioService
from trading_lab.application.trading_application import TradingApplication
from trading_lab.application.diagnostic_collector import DiagnosticCollector

from trading_lab.presentation.textual.app import StockProdigyApp



def main():

    with SQLiteConnection("data/database/trading.db") as db:
        connection = db.connection

        # DATABASE
        DatabaseInitializer(connection).create_tables()

        # REPOSITORIES
        order_repository = OrderRepository(connection)
        execution_repository = ExecutionRepository(connection)
        portfolio_repository = PortfolioRepository(connection)
        position_repository = PositionRepository(connection)
        candle_repository = CandleRepository(connection)
        snapshot_repository = PortfolioSnapshotRepository(connection)
        decision_repository = DecisionRepository(connection)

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

        # APPLICATION SERVICES
        market_analysis_service = MarketAnalysisService(
            connection=connection,
            risk_manager_factory=RiskManager
        )

        order_service = OrderService(
            connection=connection,
            order_repository=order_repository,
            execution_repository=execution_repository,
            portfolio_repository=portfolio_repository,
            position_repository=position_repository,
            candle_repository=candle_repository
        )

        portfolio_service = PortfolioService(
            portfolio=portfolio,
            snapshot_repository=snapshot_repository,
            execution_repository=execution_repository,
            connection=connection
        )

        diagnostic_collector = DiagnosticCollector()
        application = TradingApplication(
            connection=connection,
            market_analysis_service=market_analysis_service,
            order_service=order_service,
            portfolio_service=portfolio_service,
            portfolio=portfolio,
            decision_repository=decision_repository,
            order_repository=order_repository,
            diagnostic_collector=diagnostic_collector
        )

        ui = StockProdigyApp(
            trading_application=application
        )

        ui.run()


if __name__ == "__main__":
    main()
