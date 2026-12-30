
from datetime import datetime, timezone

from trading_lab.domain.services.performance_analyzer import PerformanceAnalyzer
from trading_lab.domain.services.portfolio_snapshot_builder import (
    PortfolioSnapshotBuilder
)


class PortfolioService:

    def __init__(
        self,
        portfolio,
        snapshot_repository,
        execution_repository,
        connection
    ):
        self.portfolio = portfolio
        self.snapshot_repository = snapshot_repository
        self.execution_repository = execution_repository
        self.connection = connection

    def get_performance(self, market_prices):

        analyzer = PerformanceAnalyzer(
            portfolio=self.portfolio,
            snapshot_repository=self.snapshot_repository,
            execution_repository=self.execution_repository
        )

        return analyzer.get_performance_summary(market_prices)

    def save_snapshot(self, market_prices):

        snapshot_builder = PortfolioSnapshotBuilder()

        snapshot = snapshot_builder.build(
            portfolio=self.portfolio,
            market_prices=market_prices,
            timestamp=datetime.now(timezone.utc)
        )

        try:
            self.snapshot_repository.save_snapshot(snapshot)
            self.connection.commit()
            return snapshot

        except Exception:
            self.connection.rollback()
            raise


    def get_executions(self):
        return self.execution_repository.get_all_executions()