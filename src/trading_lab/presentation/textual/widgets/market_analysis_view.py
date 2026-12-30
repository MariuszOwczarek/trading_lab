
from rich.console import Group
from rich.panel import Panel
from rich.table import Table

from textual.widgets import Static
from trading_lab.domain.services.kpi_interpreter import KPIInterpreter


class MarketAnalysisView(Static):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.kpi_interpreter = KPIInterpreter()

    def show_analysis(self, result):

        snapshot = result["market_snapshot"]
        market_state = result["market_state"]
        trend = result["trend_analysis"]
        momentum = result["momentum_analysis"]
        volume = result["volume_analysis"]
        volatility = result["volatility_analysis"]
        structure = result["market_structure_analysis"]
        levels = result["support_resistance_levels"]


        # --------------------------------------------------
        # MARKET OVERVIEW
        # --------------------------------------------------

        overview = Table(expand=True)

        overview.add_column("KPI", style="cyan")
        overview.add_column("VALUE", justify="right")
        overview.add_column("REF")
        overview.add_column("STATUS")

        overview.add_row("Symbol", snapshot.symbol, "Instrument", "-")
        overview.add_row("Timeframe", snapshot.timeframe, "Interval", "-")
        overview.add_row("Regime", market_state.regime.name, "Market state",
                        self.format_status(market_state.regime.name))
        overview.add_row("Last Price", f"{snapshot.close:.2f} PLN", "PLN", "-")
        overview.add_row("Timestamp", str(snapshot.timestamp), "UTC", "-")

        overview_panel = Panel(
            overview,
            title="MARKET OVERVIEW",
            border_style="bright_blue"
        )


        # --------------------------------------------------
        # TREND
        # --------------------------------------------------

        trend_table = Table(expand=True)
        trend_table.add_column("KPI", style="cyan")
        trend_table.add_column("VALUE", justify="right")
        trend_table.add_column("REF")
        trend_table.add_column("STATUS")

        adx_result = self.kpi_interpreter.interpret_adx(trend.adx_value)

        trend_table.add_row(
            "Direction",
            trend.direction.name,
            "BULL / BEAR",
            self.format_status(trend.direction.name)
        )

        trend_table.add_row(
            "Strength",
            trend.strength.name,
            "ADX",
            self.format_status(trend.strength.name)
        )

        trend_table.add_row(
            "ADX",
            f"{trend.adx_value:.2f}",
            adx_result[1],
            self.format_status(adx_result[0])
        )

        trend_table.add_row(
            "Bullish score",
            str(trend.bullish_score),
            "> BEAR",
            self.format_status(
                "BULLISH" if trend.bullish_score > trend.bearish_score else "N/A"
            )
        )

        trend_table.add_row(
            "Bearish score",
            str(trend.bearish_score),
            "> BULL",
            self.format_status(
                "BEARISH" if trend.bearish_score > trend.bullish_score else "N/A"
            )
        )


        # --------------------------------------------------
        # MOMENTUM
        # --------------------------------------------------

        momentum_table = Table(expand=True)

        momentum_table.add_column("KPI", style="cyan")
        momentum_table.add_column("VALUE", justify="right")
        momentum_table.add_column("REF")
        momentum_table.add_column("STATUS")

        rsi_status, rsi_reference = (
            self.kpi_interpreter.interpret_rsi(momentum.rsi_value)
        )

        macd_status, macd_reference = (
            self.kpi_interpreter.interpret_macd(
                momentum.macd_value,
                momentum.macd_signal
            )
        )

        momentum_table.add_row(
            "Direction",
            momentum.direction.name,
            "BULL / BEAR",
            self.format_status(momentum.direction.name)
        )

        momentum_table.add_row(
            "Strength",
            momentum.strength.name,
            "Score-based",
            self.format_status(momentum.strength.name)
        )

        momentum_table.add_row(
            "RSI",
            f"{momentum.rsi_value:.2f}",
            rsi_reference,
            self.format_status(rsi_status)
        )

        momentum_table.add_row(
            "MACD",
            f"{momentum.macd_value:.4f}",
            "MACD vs Signal",
            self.format_status(macd_status)
        )

        momentum_table.add_row(
            "Signal",
            f"{momentum.macd_signal:.4f}",
            "MACD reference",
            "-"
        )

        macd_histogram = momentum.macd_value - momentum.macd_signal

        momentum_table.add_row(
            "Histogram",
            f"{macd_histogram:.4f}",
            "> 0 / < 0",
            self.format_status("POSITIVE" if macd_histogram > 0
                else "NEGATIVE" if macd_histogram < 0
                else "NEUTRAL")
        )

        momentum_table.add_row(
            "Score",
            str(momentum.momentum_score),
            "BULL / BEAR",
            self.format_status(momentum.direction.name)
        )


        # --------------------------------------------------
        # VOLATILITY
        # --------------------------------------------------

        volatility_table = Table(expand=True)

        volatility_table.add_column("KPI", style="cyan")
        volatility_table.add_column("VALUE", justify="right")
        volatility_table.add_column("REF")
        volatility_table.add_column("STATUS")

        atr_status, atr_reference = (
            self.kpi_interpreter.interpret_atr_percentage(
                volatility.atr_percentage
            )
        )

        bb_status, bb_reference = (
            self.kpi_interpreter.interpret_bb_position(
                volatility.bb_position
            )
        )

        volatility_table.add_row(
            "Level",
            volatility.level.name,
            "ATR %",
            self.format_status(volatility.level.name)
        )

        volatility_table.add_row(
            "ATR",
            f"{volatility.atr_value:.2f}",
            "Price range",
            "-"
        )

        volatility_table.add_row(
            "ATR %",
            f"{volatility.atr_percentage:.2f}%",
            atr_reference,
            self.format_status(atr_status)
        )

        volatility_table.add_row(
            "BB Width",
            f"{volatility.bb_width:.2f}",
            "Historical comparison",
            self.format_status("N/A")
        )

        volatility_table.add_row(
            "BB Position",
            f"{volatility.bb_position:.2f}",
            "0.0–1.0",
            self.format_status(bb_status)
        )

        volatility_table.add_row(
            "BB Upper",
            f"{snapshot.bb_upper:.2f} PLN",
            "Upper band",
            "-"
        )

        volatility_table.add_row(
            "BB Middle",
            f"{snapshot.bb_middle:.2f} PLN",
            "SMA 20",
            "-"
        )

        volatility_table.add_row(
            "BB Lower",
            f"{snapshot.bb_lower:.2f} PLN",
            "Lower band",
            "-"
        )


        # --------------------------------------------------
        # MOVING AVERAGES
        # --------------------------------------------------

        moving_average_table = Table(expand=True)

        moving_average_table.add_column("KPI", style="cyan")
        moving_average_table.add_column("VALUE", justify="right")
        moving_average_table.add_column("REF")
        moving_average_table.add_column("STATUS")

        ema_status, ema_reference = (
            self.kpi_interpreter.interpret_moving_average(
                snapshot.close,
                snapshot.ema_20
            )
        )

        sma_status, sma_reference = (
            self.kpi_interpreter.interpret_moving_average(
                snapshot.close,
                snapshot.sma_20
            )
        )

        moving_average_table.add_row(
            "Price",
            f"{snapshot.close:.2f}",
            "EMA / SMA",
            "-"
        )

        moving_average_table.add_row(
            "EMA 20",
            f"{snapshot.ema_20:.2f}",
            "Price > EMA",
            self.format_status(ema_status)
        )

        moving_average_table.add_row(
            "SMA 20",
            f"{snapshot.sma_20:.2f}",
            "Price > SMA",
            self.format_status(sma_status)
        )


        # --------------------------------------------------
        # DIRECTIONAL INDICATORS
        # --------------------------------------------------

        dmi_table = Table(expand=True)

        dmi_table.add_column("KPI", style="cyan")
        dmi_table.add_column("VALUE", justify="right")
        dmi_table.add_column("REF")
        dmi_table.add_column("STATUS")

        dmi_difference = snapshot.plus_di - snapshot.minus_di

        dmi_status, dmi_reference = (
            self.kpi_interpreter.interpret_di(
                snapshot.plus_di,
                snapshot.minus_di
            )
        )

        dmi_table.add_row(
            "+DI",
            f"{snapshot.plus_di:.2f}",
            "> -DI",
            self.format_status("BUYERS" if snapshot.plus_di > snapshot.minus_di else "SELLERS")
        )

        dmi_table.add_row(
            "-DI",
            f"{snapshot.minus_di:.2f}",
            "< +DI",
            self.format_status("SELLERS" if snapshot.minus_di > snapshot.plus_di else "BUYERS")
        )

        dmi_table.add_row(
            "DI Diff",
            f"{dmi_difference:.2f}",
            dmi_reference,
            self.format_status(dmi_status)
        )

        # --------------------------------------------------
        # MACD HISTOGRAM
        # --------------------------------------------------

        macd_histogram = momentum.macd_value - momentum.macd_signal

        macd_table = Table(expand=True)

        macd_table.add_column("KPI", style="cyan")
        macd_table.add_column("VALUE", justify="right")
        macd_table.add_column("REF")
        macd_table.add_column("STATUS")

        macd_status = (
            "POSITIVE" if macd_histogram > 0
            else "NEGATIVE" if macd_histogram < 0
            else "NEUTRAL"
        )

        macd_table.add_row(
            "MACD",
            f"{momentum.macd_value:.4f}",
            "MACD value",
            "-"
        )

        macd_table.add_row(
            "Signal",
            f"{momentum.macd_signal:.4f}",
            "EMA 9",
            "-"
        )

        macd_table.add_row(
            "Histogram",
            f"{macd_histogram:.4f}",
            "> 0 / < 0",
            self.format_status(macd_status)
        )

        macd_table.add_row(
            "Momentum",
            momentum.direction.name,
            "MACD vs Signal",
            self.format_status(momentum.direction.name)
        )

        # --------------------------------------------------
        # MARKET CONDITIONS
        # --------------------------------------------------

        conditions_table = Table(expand=True)
        conditions_table.add_column("KPI", style="cyan")
        conditions_table.add_column("STATUS", justify="right")

        conditions = {
            "Regime": market_state.regime.name,
            "Trend": trend.direction.name,
            "Volatility": volatility.level.name,
            "Volume": volume.level.name,
        }

        for metric, value in conditions.items():
            conditions_table.add_row(
            metric,
            self.format_status(value)
            )


        # --------------------------------------------------
        # OVERALL BIAS
        # --------------------------------------------------

        # OVERALL BIAS CALCULATION
        bias_components = [
            trend.direction.name,
            momentum.direction.name,
            structure.direction.name,
        ]

        bullish_count = bias_components.count("BULLISH")
        bearish_count = bias_components.count("BEARISH")

        if bullish_count > bearish_count:
            overall_bias = "BULLISH"
        elif bearish_count > bullish_count:
            overall_bias = "BEARISH"
        else:
            overall_bias = "MIXED"


        overall_bias_table = Table(expand=True)

        overall_bias_table.add_column("KPI", style="cyan")
        overall_bias_table.add_column("VALUE", justify="right")
        overall_bias_table.add_column("REF")
        overall_bias_table.add_column("STATUS")

        overall_bias_table.add_row(
            "Trend",
            trend.direction.name,
            "Direction",
            self.format_status(trend.direction.name)
        )

        overall_bias_table.add_row(
            "Momentum",
            momentum.direction.name,
            "Direction",
            self.format_status(momentum.direction.name)
        )

        overall_bias_table.add_row(
            "Structure",
            structure.direction.name,
            "HH / HL",
            self.format_status(structure.direction.name)
        )

        overall_bias_table.add_row(
            "Overall Bias",
            overall_bias,
            "3 components",
            self.format_status(overall_bias)
        )


        # --------------------------------------------------
        # TOP DASHBOARD
        # --------------------------------------------------

        top_grid = Table.grid(
            expand=True,
            padding=(0, 1)
        )

        top_grid.add_column(ratio=1)
        top_grid.add_column(ratio=1)
        top_grid.add_column(ratio=1)

        top_grid.add_row(
            overview_panel,
            Panel(
                conditions_table,
                title="MARKET CONDITIONS",
                border_style="bright_blue"
            ),
            Panel(
                overall_bias_table,
                title="OVERALL BIAS",
                border_style="bright_blue"
            )
        )


        # --------------------------------------------------
        # BOLLINGER BANDS
        # --------------------------------------------------

        bb_table = Table(expand=True)

        bb_table.add_column("KPI", style="cyan")
        bb_table.add_column("VALUE", justify="right")
        bb_table.add_column("REF")
        bb_table.add_column("STATUS")

        bb_status, bb_reference = (
            self.kpi_interpreter.interpret_bb_position(
                volatility.bb_position
            )
        )

        bb_table.add_row(
            "Upper",
            f"{snapshot.bb_upper:.2f} PLN",
            "Upper band",
            "-"
        )

        bb_table.add_row(
            "Middle",
            f"{snapshot.bb_middle:.2f} PLN",
            "SMA 20",
            "-"
        )

        bb_table.add_row(
            "Lower",
            f"{snapshot.bb_lower:.2f} PLN",
            "Lower band",
            "-"
        )

        bb_table.add_row(
            "Position",
            f"{volatility.bb_position:.2f}",
            bb_reference,
            self.format_status(bb_status)
        )


        # --------------------------------------------------
        # VOLUME
        # --------------------------------------------------

        volume_table = Table(expand=True)

        volume_table.add_column("KPI", style="cyan")
        volume_table.add_column("VALUE", justify="right")
        volume_table.add_column("REF")
        volume_table.add_column("STATUS")

        volume_status, volume_reference = (
            self.kpi_interpreter.interpret_volume_ratio(
                volume.volume_ratio
            )
        )

        volume_table.add_row(
            "Level",
            volume.level.name,
            "Volume ratio",
            self.format_status(volume.level.name)
        )

        volume_table.add_row(
            "Current",
            f"{volume.current_volume:,.0f}",
            "Shares",
            "-"
        )

        volume_table.add_row(
            "Average",
            f"{volume.average_volume:,.0f}",
            "20 sessions",
            "-"
        )

        volume_table.add_row(
            "Ratio",
            f"{volume.volume_ratio:.2f}",
            volume_reference,
            self.format_status(volume_status)
        )


        # --------------------------------------------------
        # MARKET STRUCTURE
        # --------------------------------------------------

        structure_table = Table(expand=True)

        structure_table.add_column("KPI", style="cyan")
        structure_table.add_column("VALUE", justify="right")
        structure_table.add_column("REF")
        structure_table.add_column("STATUS")

        structure_table.add_row(
            "Direction",
            structure.direction.name,
            "HH / HL",
            self.format_status(structure.direction.name)
        )

        for classification, swings in structure.latest_swings.items():

            if not swings:
                structure_table.add_row(
                    classification.name,
                    "-",
                    "-"
                )
                continue

            for swing in swings:

                structure_table.add_row(
                    classification.name,
                    f"{swing.price:.2f} PLN",
                    "Swing price",
                    swing.timestamp.strftime("%Y-%m-%d")
                )


        # --------------------------------------------------
        # SUPPORT & RESISTANCE
        # --------------------------------------------------

        levels_table = Table(expand=True)

        levels_table.add_column("Type", style="cyan")
        levels_table.add_column("Price", justify="right")
        levels_table.add_column("Touches", justify="right")

        current_price = snapshot.close

        supports = sorted(
            (
                level for level in levels
                if level.level_type.name == "SUPPORT"
                and level.price <= current_price
            ),
            key=lambda item: item.price,
            reverse=True
        )[:3]

        resistances = sorted(
            (
                level for level in levels
                if level.level_type.name == "RESISTANCE"
                and level.price >= current_price
            ),
            key=lambda item: item.price
        )[:3]

        nearby_levels = sorted(
            supports + resistances,
            key=lambda item: item.price
        )

        for level in nearby_levels:

            color = (
                "green"
                if level.level_type.name == "SUPPORT"
                else "red"
            )

            levels_table.add_row(
                f"[{color}]{level.level_type.name}[/{color}]",
                f"{level.price:.2f} PLN",
                str(level.touches)
            )

        if not nearby_levels:
            levels_table.add_row("-", "-", "-")


        # --------------------------------------------------
        # THREE-COLUMN DIAGNOSTICS
        # --------------------------------------------------

        analysis_grid = Table.grid(
            expand=True,
            padding=(0, 1)
        )

        analysis_grid.add_column(ratio=1)
        analysis_grid.add_column(ratio=1)
        analysis_grid.add_column(ratio=1)

        analysis_grid.add_row(
            Panel(
                trend_table,
                title="TREND DIAGNOSTICS",
                border_style="bright_blue"
            ),
            Panel(
                momentum_table,
                title="MOMENTUM",
                border_style="bright_blue"
            ),
            Panel(
                volume_table,
                title="VOLUME ANALYSIS",
                border_style="bright_blue"
            )
        )

        analysis_grid.add_row(
            Panel(
                levels_table,
                title="SUPPORT & RESISTANCE",
                border_style="bright_blue"
            ),
            Panel(
                moving_average_table,
                title="MOVING AVERAGES",
                border_style="bright_blue"
            ),
            Panel(
                dmi_table,
                title="DIRECTIONAL INDICATORS",
                border_style="bright_blue"
            )
        )

        analysis_grid.add_row(
            Panel(
                structure_table,
                title="MARKET STRUCTURE",
                border_style="bright_blue"
            ),            
            Panel(
                macd_table,
                title="MACD HISTOGRAM",
                border_style="bright_blue"
            ),
            Panel(
                volatility_table,
                title="VOLATILITY & BOLLINGER BANDS",
                border_style="bright_blue"
            )
        )


        # --------------------------------------------------
        # FINAL LAYOUT
        # --------------------------------------------------

        content = Group(
            top_grid,
            analysis_grid
        )

        self.update(content)



    def format_status(self, status: str) -> str:
        status = status.upper()

        if status in ("BULLISH", "POSITIVE", "BUYERS", "ABOVE"):
            color = "green"

        elif status in ("BEARISH", "NEGATIVE", "SELLERS", "LOW"):
            color = "red"

        elif status in (
            "NEUTRAL", "MIXED", "N/A", "NORMAL",
            "MID ZONE", "MODERATE", "RANGING"
        ):
            color = "yellow"

        elif status in ("STRONG", "VERY STRONG", "TRENDING"):
            color = "#3498DB"

        elif status == "UNCERTAIN":
            color = "dim white"

        else:
            color = "white"

        return f"[{color}]{status}[/{color}]"
