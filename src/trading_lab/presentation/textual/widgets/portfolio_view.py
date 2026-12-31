
from rich.console import Group
from rich.panel import Panel
from rich.table import Table

from textual.widgets import Static


class PortfolioView(Static):

    def show_portfolio(self, result):

        portfolio = result["portfolio"]
        performance = result["performance"]

        # PORTFOLIO OVERVIEW
        overview = Table.grid(padding=(0, 3))
        overview.add_column(style="bold cyan")
        overview.add_column(style="white")

        overview.add_row(
            "Initial capital",
            f"{portfolio.initial_capital} PLN"
        )

        overview.add_row(
            "Available cash",
            f"{portfolio.cash} PLN"
        )

        overview.add_row(
            "Realized P&L",
            f"{portfolio.realized_pnl} PLN"
        )

        overview.add_row(
            "Total equity",
            f"{performance['equity']} PLN"
        )

        overview.add_row(
            "Total return",
            f"{performance['total_return']}%"
        )

        overview_panel = Panel(
            overview,
            title="PORTFOLIO OVERVIEW",
            border_style="bright_blue"
        )

        # OPEN POSITIONS
        positions_table = Table(
            title="OPEN POSITIONS",
            expand=True
        )

        positions_table.add_column("Symbol", style="cyan")
        positions_table.add_column("Quantity", justify="right")
        positions_table.add_column("Average Price", justify="right")
        positions_table.add_column("Market Value", justify="right")

        for symbol, position in portfolio.positions.items():

            market_price = result["market_snapshot"].close

            market_value = position.quantity * market_price

            positions_table.add_row(
                symbol,
                str(position.quantity),
                f"{position.average_entry_price} PLN",
                f"{market_value} PLN"
            )

        if not portfolio.positions:
            positions_table.add_row(
                "-",
                "-",
                "-",
                "No open positions"
            )

        self.update(
            Group(
                overview_panel,
                positions_table
            )
        )
