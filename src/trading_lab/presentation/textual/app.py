
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Header, Footer, Static, Button

from trading_lab.presentation.textual.widgets.market_analysis_view import (
    MarketAnalysisView
)
from trading_lab.presentation.textual.widgets.trading_signal_view import (
    TradingSignalView
)
from trading_lab.presentation.textual.widgets.portfolio_view import (
    PortfolioView
)
from trading_lab.presentation.textual.widgets.orders_view import (
    OrdersView
)
from trading_lab.presentation.textual.widgets.decision_journal_view import (
    DecisionJournalView
)
from trading_lab.presentation.textual.widgets.performance_view import (
    PerformanceView
)


class StockProdigyApp(App):

    TITLE = "STOCK PRODIGY ONE"
    SUB_TITLE = "Investment & Trading Laboratory"

    CSS = """
    Screen {
        background: #101820;
    }

    #dashboard {
        height: 7;
        margin: 1 2;
    }

    .metric {
        width: 1fr;
        border: round #8e44ad;
        padding: 1;
        margin-right: 1;
    }

    #main-menu {
        width: 28;
        border: round #8e44ad;
        padding: 1;
        margin: 1 0 1 2;
    }

    #content {
        border: round #8e44ad;
        padding: 1;
        margin: 1 2 1 1;
        width: 1fr;
        height: 1fr;
    }

    .panel {
        display: none;
        width: 1fr;
        height: auto;
    }

    #dashboard_view {
        display: block;
    }

    Button {
        width: 100%;
        margin-bottom: 1;
    }
    """

    def __init__(self, trading_application):
        super().__init__()

        self.trading_application = trading_application
        self.last_result = None

    def compose(self) -> ComposeResult:

        yield Header()

        with Horizontal(id="dashboard"):

            yield Static(
                "PORTFOLIO EQUITY\n10 000 PLN",
                classes="metric",
                id="equity"
            )

            yield Static(
                "MARKET REGIME\nWaiting for analysis",
                classes="metric",
                id="regime"
            )

            yield Static(
                "TRADING STATUS\nREADY",
                classes="metric",
                id="status"
            )

        with Horizontal():

            with Vertical(id="main-menu"):

                yield Static("[bold]MAIN MENU[/bold]")

                yield Button("Dashboard", id="dashboard_btn")
                yield Button("Market Analysis", id="market_btn")
                yield Button("Trading Signals", id="signals_btn")
                yield Button("Portfolio", id="portfolio_btn")
                yield Button("Orders", id="orders_btn")
                yield Button("Decision Journal", id="journal_btn")
                yield Button("Performance", id="performance_btn")

                yield Button(
                    "Run Trading Cycle",
                    id="run_cycle",
                    variant="success"
                )

            with VerticalScroll(id="content"):

                yield Static(
                    "STOCK PRODIGY ONE\n\n"
                    "Trading dashboard\n\n"
                    "Run Trading Cycle to start analysis.",
                    id="dashboard_view",
                    classes="panel"
                )

                yield MarketAnalysisView(
                    id="market_view",
                    classes="panel"
                )

                yield TradingSignalView(
                    id="signals_view",
                    classes="panel"
                )

                yield PortfolioView(
                    id="portfolio_view",
                    classes="panel"
                )

                yield OrdersView(
                    id="orders_view",
                    classes="panel"
                )

                yield DecisionJournalView(
                    id="journal_view",
                    classes="panel"
                )

                yield PerformanceView(
                    id="performance_view",
                    classes="panel"
                )

        yield Footer()

    # --------------------------------------------------
    # NAVIGATION
    # --------------------------------------------------

    def show_panel(self, panel_id):

        panels = [
            "dashboard_view",
            "market_view",
            "signals_view",
            "portfolio_view",
            "orders_view",
            "journal_view",
            "performance_view"
        ]

        for panel in panels:

            widget = self.query_one(f"#{panel}", Static)
            widget.display = panel == panel_id

    def on_button_pressed(self, event: Button.Pressed):

        button_id = event.button.id

        if button_id == "run_cycle":
            self.run_trading_cycle()

        elif button_id == "dashboard_btn":
            self.show_dashboard()

        elif button_id == "market_btn":
            self.show_market_analysis()

        elif button_id == "signals_btn":
            self.show_signals()

        elif button_id == "portfolio_btn":
            self.show_portfolio()

        elif button_id == "orders_btn":
            self.show_orders()

        elif button_id == "journal_btn":
            self.show_journal()

        elif button_id == "performance_btn":
            self.show_performance()

    # --------------------------------------------------
    # TRADING CYCLE
    # --------------------------------------------------

    def run_trading_cycle(self):

        self.query_one("#status", Static).update(
            "TRADING STATUS\nANALYZING..."
        )

        try:

            self.last_result = self.trading_application.run_cycle()

            result = self.last_result

            self.query_one("#equity", Static).update(
                f"PORTFOLIO EQUITY\n"
                f"{result['portfolio_snapshot'].equity} PLN"
            )

            self.query_one("#regime", Static).update(
                f"MARKET REGIME\n"
                f"{result['market_state'].regime.name}"
            )

            self.query_one("#status", Static).update(
                "TRADING STATUS\nCYCLE COMPLETED"
            )

            self.show_dashboard()

        except Exception as error:

            self.query_one("#status", Static).update(
                "TRADING STATUS\nERROR"
            )

            self.query_one("#dashboard_view", Static).update(
                f"Trading cycle failed:\n\n{error}"
            )

            self.show_panel("dashboard_view")

    # --------------------------------------------------
    # VIEWS
    # --------------------------------------------------

    def show_dashboard(self):

        self.show_panel("dashboard_view")

    def show_market_analysis(self):

        if self.last_result is None:
            self.show_no_data()
            return

        view = self.query_one("#market_view", MarketAnalysisView)
        view.show_analysis(self.last_result)

        self.show_panel("market_view")

    def show_signals(self):

        if self.last_result is None:
            self.show_no_data()
            return

        view = self.query_one("#signals_view", TradingSignalView)
        view.show_signal(self.last_result)

        self.show_panel("signals_view")

    def show_portfolio(self):

        if self.last_result is None:
            self.show_no_data()
            return

        view = self.query_one("#portfolio_view", PortfolioView)
        view.show_portfolio(self.last_result)

        self.show_panel("portfolio_view")

    def show_orders(self):

        if self.last_result is None:
            self.show_no_data()
            return

        view = self.query_one("#orders_view", OrdersView)
        view.show_orders(self.last_result)

        self.show_panel("orders_view")

    def show_journal(self):

        if self.last_result is None:
            self.show_no_data()
            return

        view = self.query_one("#journal_view", DecisionJournalView)
        view.show_decisions(self.last_result)

        self.show_panel("journal_view")

    def show_performance(self):

        if self.last_result is None:
            self.show_no_data()
            return

        view = self.query_one("#performance_view", PerformanceView)
        view.show_performance(self.last_result)

        self.show_panel("performance_view")

    # --------------------------------------------------
    # HELPERS
    # --------------------------------------------------

    def show_no_data(self):

        self.query_one("#dashboard_view", Static).update(
            "No trading data available.\n\n"
            "Run Trading Cycle first."
        )

        self.show_panel("dashboard_view")
