
from rich.table import Table
from rich.panel import Panel

from textual.widgets import Static


class DecisionJournalView(Static):

    def show_decisions(self, result):

        decisions = result.get("decisions", [])

        table = Table(
            title="TRADING DECISION HISTORY",
            expand=True
        )

        table.add_column("ID", justify="right")
        table.add_column("Symbol", style="cyan")
        table.add_column("Timestamp")
        table.add_column("Signal")
        table.add_column("Market Regime")
        table.add_column("Risk")
        table.add_column("Risk Reason")
        table.add_column("Reason")

        for decision in decisions:

            signal_name = decision.signal.name

            signal_color = {
                "BUY": "green",
                "SELL": "red",
                "HOLD": "yellow",
                "NO_TRADE": "dim"
            }.get(signal_name, "white")

            risk_status = (
                "[green]APPROVED[/green]"
                if decision.risk_approved
                else "[red]REJECTED[/red]"
            )

            table.add_row(
                str(decision.decision_id),
                decision.symbol,
                str(decision.market_timestamp),
                f"[{signal_color}]{signal_name}[/{signal_color}]",
                decision.market_regime,
                risk_status,
                decision.risk_reason or "-",
                decision.reason
            )

        if not decisions:
            table.add_row(
                "-", "-", "-", "-", "-", "-", 
                "No decisions recorded"
            )

        panel = Panel(
            table,
            title="DECISION JOURNAL",
            border_style="bright_blue"
        )

        self.update(panel)
