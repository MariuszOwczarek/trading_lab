from decimal import Decimal
from datetime import datetime
from trading_lab.domain.models.portfolio import Portfolio
from trading_lab.domain.models.portfolio_snapshot import PortfolioSnapshot


class PortfolioSnapshotBuilder:

    def build(self, portfolio: Portfolio, market_prices: dict[str, Decimal], timestamp: datetime) -> PortfolioSnapshot:
        positions_value = Decimal("0")
        unrealized_pnl = Decimal("0")
        

        for symbol, position in portfolio.positions.items():
            current_price = market_prices.get(symbol)

            if current_price is None:
                raise ValueError(f"Missing market price for {symbol}")

            positions_value += position.quantity * current_price
            unrealized_pnl += (position.quantity * (current_price - position.average_entry_price))


        equity = portfolio.cash + positions_value    

        return PortfolioSnapshot(
            timestamp=timestamp,
            cash=portfolio.cash,
            positions_value=positions_value,
            equity=equity,
            realized_pnl=portfolio.realized_pnl,
            unrealized_pnl=unrealized_pnl,
        )


        