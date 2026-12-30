from trading_lab.domain.models.portfolio_snapshot import PortfolioSnapshot
from trading_lab.infrastructure.persistence.sqlite.repositories.base_repository import BaseRepository
from datetime import datetime
from decimal import Decimal


class PortfolioSnapshotRepository(BaseRepository):

    def save_snapshot(self, snapshot: PortfolioSnapshot) -> None:
        values = (
            snapshot.timestamp.isoformat(),
            str(snapshot.cash),
            str(snapshot.positions_value),
            str(snapshot.equity),
            str(snapshot.realized_pnl),
            str(snapshot.unrealized_pnl),
        )

        sql = """
            INSERT INTO portfolio_snapshots (
                timestamp,
                cash,
                positions_value,
                equity,
                realized_pnl,
                unrealized_pnl
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """

        self._connection.execute(sql, values)



    def get_snapshots(self) -> list[PortfolioSnapshot]:
            sql_select = """
                SELECT
                    timestamp,
                    cash,
                    positions_value,
                    equity,
                    realized_pnl,
                    unrealized_pnl
                FROM portfolio_snapshots
                ORDER BY timestamp ASC;
            """
    
            cursor = self._connection.execute(
                sql_select
            )
            
            rows = cursor.fetchall()

            snapshots = []
            for row in rows:
                snapshot = PortfolioSnapshot(
                    timestamp=datetime.fromisoformat(row[0]),
                    cash=Decimal(row[1]),
                    positions_value=Decimal(row[2]),
                    equity=Decimal(row[3]),
                    realized_pnl=Decimal(row[4]),
                    unrealized_pnl=Decimal(row[5]),
                )

                snapshots.append(snapshot)

            return snapshots



    def get_latest_snapshot(self) -> PortfolioSnapshot | None:
        sql_select = """
            SELECT
                timestamp,
                cash,
                positions_value,
                equity,
                realized_pnl,
                unrealized_pnl
            FROM portfolio_snapshots
            ORDER BY timestamp DESC
            LIMIT 1;
        """

        cursor = self._connection.execute(
            sql_select
        )
        
        row = cursor.fetchone()

        if row is None:
            return None
        
        return PortfolioSnapshot(
            timestamp=datetime.fromisoformat(row[0]),
            cash=Decimal(row[1]),
            positions_value=Decimal(row[2]),
            equity=Decimal(row[3]),
            realized_pnl=Decimal(row[4]),
            unrealized_pnl=Decimal(row[5]),
        )

            