from trading_lab.infrastructure.persistence.sqlite.repositories.base_repository import BaseRepository
from trading_lab.domain.models.portfolio import Portfolio
from datetime import datetime, timezone
from decimal import Decimal



class PortfolioRepository(BaseRepository):

    def save_portfolio(self, portfolio: Portfolio) -> None:
        values = (
            1,
            str(portfolio.initial_capital),
            str(portfolio.cash),
            str(portfolio.realized_pnl),
            datetime.now(timezone.utc).isoformat()
        )

        sql = """
            INSERT INTO portfolio (
                id,
                initial_capital,
                cash,
                realized_pnl,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(id)
            DO UPDATE SET
                initial_capital = excluded.initial_capital,
                cash = excluded.cash,
                realized_pnl = excluded.realized_pnl,
                updated_at = excluded.updated_at;
        """

        self._connection.execute(sql, values)


    def get_portfolio(self) -> Portfolio | None:
    
            values = (1,)
            sql_select = """
                SELECT
                    id,
                    initial_capital,
                    cash,
                    realized_pnl,
                    updated_at
                FROM portfolio
                WHERE id = ?;
            """
    
            cursor = self._connection.execute(
                sql_select, values
            )
            row = cursor.fetchone()
    
            if row is None:
                return None
            
            return Portfolio(
                initial_capital=Decimal(row[1]),
                cash=Decimal(row[2]),
                positions={},
                realized_pnl=Decimal(row[3])
            )