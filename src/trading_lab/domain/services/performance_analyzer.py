from trading_lab.domain.models.portfolio import Portfolio
from trading_lab.domain.models.portfolio_snapshot import PortfolioSnapshot
from trading_lab.domain.models.order import OrderSide
from trading_lab.infrastructure.persistence.sqlite.repositories.portfolio_snapshot_repository import PortfolioSnapshotRepository
from trading_lab.infrastructure.persistence.sqlite.repositories.execution_repository import ExecutionRepository, Execution
from decimal import Decimal
from datetime import datetime


class PerformanceAnalyzer:
    def __init__(self, portfolio: Portfolio, snapshot_repository: PortfolioSnapshotRepository, execution_repository: ExecutionRepository):
        self.portfolio = portfolio
        self.snapshot_repository = snapshot_repository
        self.execution_repository = execution_repository



    def get_realized_pnl(self) -> Decimal:
        return self.portfolio.realized_pnl



    def get_unrealized_pnl(self, market_prices: dict[str, Decimal]) -> Decimal:
        return self.portfolio.get_unrealized_pnl(market_prices)



    def get_equity(self, market_prices: dict[str, Decimal]) -> Decimal:
        return self.portfolio.calculate_equity(market_prices)



    def get_total_return(self, market_prices: dict[str, Decimal]) -> Decimal:
        equity = self.get_equity(market_prices)
        initial_capital = self.portfolio.initial_capital

        if initial_capital <= 0:
            raise ValueError("Initial capital must be greater than 0")
        
        return ((equity - initial_capital) / initial_capital) * Decimal("100")



    def get_executions(self) -> list[Execution]:
        return self.execution_repository.get_all_executions()



    def calculate_realized_trade_pnls(self, executions: list[Execution]) -> list[Decimal]:

        positions = {}
        realized_pnls = []
        for execution in executions:
            if execution.side == OrderSide.BUY:

                symbol = execution.symbol

                if symbol not in positions:
                    positions[symbol] = {
                        "quantity": 0,
                        "total_cost": Decimal("0")
                    }

                positions[symbol]["quantity"] += execution.quantity
                positions[symbol]["total_cost"] += (execution.quantity * execution.price)
                positions[symbol]["average_price"] = (positions[symbol]["total_cost"] / positions[symbol]["quantity"])
            
            elif execution.side == OrderSide.SELL:
                
                symbol = execution.symbol

                if symbol not in positions:
                    raise ValueError(f"No position for {symbol}")

                position = positions[symbol]

                if execution.quantity > position["quantity"]:
                    raise ValueError(f"Insufficient quantity for {symbol}")

                pnl = (execution.price - position["average_price"]) * execution.quantity
                position["quantity"] -= execution.quantity
                position["total_cost"] -= (position["average_price"] * execution.quantity)

                if position["quantity"] == 0:
                    del positions[symbol]

                realized_pnls.append(pnl)
        
        return realized_pnls




    def calculate_equity_curve(self, snapshots: list[PortfolioSnapshot]) -> list[tuple[datetime, Decimal]]:

        equity_curve = []

        for snapshot in sorted(snapshots, key=lambda item: item.timestamp):
            equity_curve.append((snapshot.timestamp, snapshot.equity))

        return equity_curve



    def calculate_max_drawdown(self, equity_curve: list[tuple[datetime, Decimal]]) -> Decimal:
        peak = Decimal("0")
        max_drawdown = Decimal("0")

        for timestamp, equity in equity_curve: 
            if equity > peak:
                peak = equity

            if peak == 0:
                continue

            drawdown = ((equity - peak) / peak ) * 100

            if drawdown < max_drawdown:
                max_drawdown = drawdown  
        
        return max_drawdown



    def get_max_drawdown(self) -> Decimal:
        snapshots = self.snapshot_repository.get_snapshots()

        equity_curve = self.calculate_equity_curve(snapshots)

        return self.calculate_max_drawdown(equity_curve)



    def calculate_gross_profit(self, realized_pnls: list[Decimal]) -> Decimal:
        return sum(
            (pnl for pnl in realized_pnls if pnl > 0),
            Decimal("0")
        )



    def calculate_gross_loss(self, realized_pnls: list[Decimal]) -> Decimal:
        return sum(
            (abs(pnl) for pnl in realized_pnls if pnl < 0),
            Decimal("0")
        )

    def calculate_profit_factor(self, realized_pnls: list[Decimal]) -> Decimal | None:
        gross_profit = self.calculate_gross_profit(realized_pnls)
        gross_loss = self.calculate_gross_loss(realized_pnls)

        if gross_loss == 0:
            return None

        return gross_profit / gross_loss



    def calculate_winning_trades(self, realized_pnls: list[Decimal]) -> int:
        return sum(1 for pnl in realized_pnls if pnl > 0)
    
    
    
    def calculate_losing_trades(self, realized_pnls: list[Decimal]) -> int:
        return sum(1 for pnl in realized_pnls if pnl < 0)
    
    
    
    def calculate_win_rate(self, realized_pnls: list[Decimal]) -> Decimal | None:
        total_trades = len(realized_pnls)

        if total_trades == 0:
            return None

        winning_trades = self.calculate_winning_trades(realized_pnls)

        return (Decimal(winning_trades) / Decimal(total_trades)) * Decimal("100")




    def calculate_average_win(self, realized_pnls: list[Decimal]) -> Decimal | None:
        winning_pnls = [pnl for pnl in realized_pnls if pnl > 0]

        if not winning_pnls:
            return None

        return sum(winning_pnls, Decimal("0")) / Decimal(len(winning_pnls))




    def calculate_average_loss(self, realized_pnls: list[Decimal]) -> Decimal | None:
        losing_pnls = [abs(pnl) for pnl in realized_pnls if pnl < 0]

        if not losing_pnls:
            return None

        return sum(losing_pnls, Decimal("0")) / Decimal(len(losing_pnls))




    def calculate_expectancy(self, realized_pnls: list[Decimal]) -> Decimal | None:
        if not realized_pnls:
            return None

        winning_trades = self.calculate_winning_trades(realized_pnls)
        losing_trades = self.calculate_losing_trades(realized_pnls)

        win_rate = Decimal(winning_trades) / Decimal(len(realized_pnls))
        loss_rate = Decimal(losing_trades) / Decimal(len(realized_pnls))

        average_win = self.calculate_average_win(realized_pnls) or Decimal("0")
        average_loss = self.calculate_average_loss(realized_pnls) or Decimal("0")

        return (win_rate * average_win) - (loss_rate * average_loss)




    def calculate_payoff_ratio(self, realized_pnls: list[Decimal]) -> Decimal | None:
        average_win = self.calculate_average_win(realized_pnls)
        average_loss = self.calculate_average_loss(realized_pnls)

        if average_win is None or average_loss is None or average_loss == 0:
            return None

        return average_win / average_loss




    def calculate_best_trade(self, realized_pnls: list[Decimal]) -> Decimal | None:
        return max(realized_pnls) if realized_pnls else None




    def calculate_worst_trade(self, realized_pnls: list[Decimal]) -> Decimal | None:
        return min(realized_pnls) if realized_pnls else None




    def calculate_total_closed_trades(self, realized_pnls: list[Decimal]) -> int:
        return len(realized_pnls)




    def calculate_cagr(self) -> Decimal | None:
        snapshots = self.snapshot_repository.get_snapshots()

        if not snapshots:
            return None

        first_snapshot = min(
            snapshots,
            key=lambda item: item.timestamp
        )

        last_snapshot = max(
            snapshots,
            key=lambda item: item.timestamp
        )

        initial_equity = self.portfolio.initial_capital
        final_equity = last_snapshot.equity

        if initial_equity <= 0 or final_equity <= 0:
            return None

        elapsed_days = Decimal(str(
            (
                last_snapshot.timestamp
                - first_snapshot.timestamp
            ).total_seconds()
        )) / Decimal("86400")

        if elapsed_days < Decimal("30"):
            return None

        years = elapsed_days / Decimal("365.25")

        return (
            (final_equity / initial_equity)
            ** (Decimal("1") / years)
            - Decimal("1")
        ) * Decimal("100")



    def get_performance_summary(self, market_prices: dict[str, Decimal]) -> dict[str, Decimal | int | None]:

        latest_snapshot = self.snapshot_repository.get_latest_snapshot()

        latest_equity = (
            latest_snapshot.equity
            if latest_snapshot is not None
            else Decimal("0")
        )

        executions = self.get_executions()
        realized_pnls = self.calculate_realized_trade_pnls(executions)
        profit_factor = self.calculate_profit_factor(realized_pnls)

        winning_trades = self.calculate_winning_trades(realized_pnls)
        losing_trades = self.calculate_losing_trades(realized_pnls)
        win_rate = self.calculate_win_rate(realized_pnls)

        average_win = self.calculate_average_win(realized_pnls)
        average_loss = self.calculate_average_loss(realized_pnls)

        expectancy = self.calculate_expectancy(realized_pnls)

        payoff_ratio = self.calculate_payoff_ratio(realized_pnls)
        best_trade = self.calculate_best_trade(realized_pnls)
        worst_trade = self.calculate_worst_trade(realized_pnls)
        total_closed_trades = self.calculate_total_closed_trades(realized_pnls)
        cagr = self.calculate_cagr()

        summary = {
            "initial_capital": self.portfolio.initial_capital,
            "realized_pnl": self.get_realized_pnl(),
            "unrealized_pnl": self.get_unrealized_pnl(market_prices),
            "equity": self.get_equity(market_prices),
            "total_return": self.get_total_return(market_prices),
            "max_drawdown": self.get_max_drawdown(),
            "snapshot_count": len(self.snapshot_repository.get_snapshots()),
            "equity_curve": self.calculate_equity_curve(
                self.snapshot_repository.get_snapshots()
            ),
            "latest_equity": latest_equity,
            "profit_factor": profit_factor,
            "winning_trades": winning_trades,
            "losing_trades": losing_trades,
            "win_rate": win_rate,
            "average_win": average_win,
            "average_loss": average_loss,
            "expectancy": expectancy,
            "payoff_ratio": payoff_ratio,
            "best_trade": best_trade,
            "worst_trade": worst_trade,
            "total_closed_trades": total_closed_trades,
            "cagr": cagr,
        }
        return summary