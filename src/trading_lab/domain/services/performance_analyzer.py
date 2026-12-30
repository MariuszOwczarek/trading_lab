from trading_lab.domain.models.portfolio import Portfolio
from decimal import Decimal



class PerformanceAnalyzer:
    def __init__(self, portfolio: Portfolio):
        self.portfolio = portfolio


    def get_realized_pnl(self) -> Decimal:
        return self.portfolio.realized_pnl


    def get_unrealized_pnl(self, market_prices: dict[str, Decimal]) -> Decimal:
        return self.portfolio.get_unrealized_pnl(market_prices)



    def get_equity(self, market_prices: dict[str, Decimal]) -> Decimal:
        return self.portfolio.calculate_equity(market_prices)


    def get_total_return(self, market_prices: dict[str, Decimal]) -> Decimal:
        equity = self.get_equity(market_prices)
        initial_capital = self.portfolio.initial_capital
        return ((equity - initial_capital) / initial_capital) * Decimal("100")


    def get_performance_summary(self, market_prices: dict[str, Decimal]) -> dict[str, Decimal]:

        summary = {
                    "realized_pnl": self.get_realized_pnl(),
                    "unrealized_pnl": self.get_unrealized_pnl(market_prices),
                    "equity": self.get_equity(market_prices),
                    "total_return": self.get_total_return(market_prices)
        }
        return summary