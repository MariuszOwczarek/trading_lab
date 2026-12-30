
from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from textual.widgets import Static


class TradingSignalView(Static):

    def show_signal(self, result):

        signal = result["signal"]
        risk = result["risk_assessment"]

        signal_name = signal.signal_type.name

        signal_colors = {
            "BUY": "green",
            "SELL": "red",
            "HOLD": "yellow",
            "NO_TRADE": "dim"
        }

        signal_color = signal_colors.get(signal_name, "white")

        # SIGNAL PANEL
        signal_text = Text(
            signal_name,
            style=f"bold {signal_color}"
        )

        signal_panel = Panel(
            Group(
                signal_text,
                Text(f"\nSymbol: {signal.symbol}"),
                Text(f"Market price: {signal.price} PLN"),
                Text(f"Reason: {signal.reason}")
            ),
            title="TRADING SIGNAL",
            border_style=signal_color,
            expand=True
        )

        # RISK TABLE
        risk_table = Table(
            title="RISK ASSESSMENT",
            expand=True
        )

        risk_table.add_column("Parameter", style="cyan")
        risk_table.add_column("Value", justify="right")
        risk_table.add_column("Status")

        risk_table.add_row(
            "Risk approval",
            str(risk.approved),
            "[green]APPROVED[/green]" if risk.approved
            else "[red]REJECTED[/red]"
        )

        risk_percentage = (
            risk.risk_amount / result["portfolio"].initial_capital * 100
            if result.get("portfolio") and result["portfolio"].initial_capital > 0
            else 0
        )

        risk_table.add_row(
            "Risk amount",
            f"{risk.risk_amount:.2f} PLN",
            f"{risk_percentage:.2f}% of capital"
        )

        risk_table.add_row(
            "Position size",
            str(risk.position_size),
            "Shares"
        )

        position_value = signal.price * risk.position_size

        risk_table.add_row(
            "Position value",
            f"{position_value:.2f} PLN",
            "Total purchase value"
        )

        risk_table.add_row(
            "Stop loss",
            f"{risk.stop_loss} PLN",
            "Risk protection"
        )

        risk_table.add_row(
            "Risk reason",
            risk.reason,
            ""
        )

        self.update(
            Group(
                signal_panel,
                risk_table
            )
        )
