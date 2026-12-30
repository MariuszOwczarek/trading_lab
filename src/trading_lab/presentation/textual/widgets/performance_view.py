
from rich.console import Group
from rich.panel import Panel
from rich.table import Table


from textual.widgets import Static


class PerformanceView(Static):

    def show_performance(self, result):

        performance = result["performance"]

        # PERFORMANCE METRICS
        metrics = [
            ("Initial Capital", "initial_capital"),
            ("Current Equity", "equity"),
            ("Total Return", "total_return"),
            ("Realized P&L", "realized_pnl"),
            ("Unrealized P&L", "unrealized_pnl"),
            ("Maximum Drawdown", "max_drawdown"),
            ("Win Rate", "win_rate"),
            ("Profit Factor", "profit_factor"),
            ("Total Trades", "total_closed_trades"),
            ("Average Win", "average_win"),
            ("Average Loss", "average_loss"),
            ("Expectancy", "expectancy"),
            ("Payoff Ratio", "payoff_ratio"),
            ("CAGR", "cagr")
        ]

        table = Table(
            title="PERFORMANCE METRICS",
            expand=True
        )

        table.add_column("Metric", style="cyan")
        table.add_column("Value", justify="right")

        for label, key in metrics:

            value = performance.get(key)

            if value is None:
                formatted_value = "N/A"
                style = "white"

            elif key in ("initial_capital", "equity", "realized_pnl",
                        "unrealized_pnl", "average_win", "average_loss",
                        "expectancy"):

                formatted_value = f"{value:,.2f} PLN"

                style = (
                    "green" if value > 0
                    else "red" if value < 0
                    else "white"
                )

            elif key in ("total_return", "max_drawdown", "win_rate", "cagr"):
                formatted_value = f"{value:.2f}%"
                style = "white"

            elif key == "profit_factor":
                formatted_value = f"{value:.2f}"
                style = "white"

            else:
                formatted_value = str(value)
                style = "white"

            table.add_row(
                label,
                f"[{style}]{formatted_value}[/{style}]"
            )

        panel = Panel(
            table,
            title="TRADING PERFORMANCE",
            border_style="bright_blue"
        )

    

        self.update(panel)
