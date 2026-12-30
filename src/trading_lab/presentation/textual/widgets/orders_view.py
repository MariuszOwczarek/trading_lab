
from rich.console import Group
from rich.panel import Panel
from rich.table import Table

from textual.widgets import Static


class OrdersView(Static):

    def show_orders(self, result):

        orders = result.get("pending_orders", [])
        executions = result.get("executions", [])

        # PENDING ORDERS
        orders_table = Table(expand=True)

        orders_table.add_column("Order ID", justify="right")
        orders_table.add_column("Symbol", style="cyan")
        orders_table.add_column("Side")
        orders_table.add_column("Quantity", justify="right")
        orders_table.add_column("Created At")
        orders_table.add_column("Status")

        for order in orders:
            side_color = (
                "green" if order.side.name == "BUY"
                else "red"
            )

            orders_table.add_row(
                str(order.order_id),
                order.symbol,
                f"[{side_color}]{order.side.name}[/{side_color}]",
                str(order.quantity),
                str(order.created_at),
                order.status.name
            )

        if not orders:
            orders_table.add_row("-", "-", "-", "-", "-", "No pending orders")

        # EXECUTION HISTORY
        executions_table = Table(expand=True)

        executions_table.add_column("Execution ID", justify="right")
        executions_table.add_column("Order ID", justify="right")
        executions_table.add_column("Symbol", style="cyan")
        executions_table.add_column("Side")
        executions_table.add_column("Quantity", justify="right")
        executions_table.add_column("Price", justify="right")
        executions_table.add_column("Executed At")

        for execution in executions:
            side_color = (
                "green" if execution.side.name == "BUY"
                else "red"
            )

            executions_table.add_row(
                str(execution.execution_id),
                str(execution.order_id),
                execution.symbol,
                f"[{side_color}]{execution.side.name}[/{side_color}]",
                str(execution.quantity),
                f"{execution.price:.2f} PLN",
                str(execution.executed_at)
            )

        if not executions:
            executions_table.add_row("-", "-", "-", "-", "-", "-", "No executions")

        self.update(
            Group(
                Panel(
                    orders_table,
                    title="PENDING ORDERS",
                    border_style="bright_blue"
                ),
                Panel(
                    executions_table,
                    title="EXECUTION HISTORY",
                    border_style="bright_blue"
                )
            )
        )
