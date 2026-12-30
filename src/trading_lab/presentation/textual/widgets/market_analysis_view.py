
from rich.console import Group
from rich.panel import Panel
from rich.table import Table

from textual.widgets import Static


class MarketAnalysisView(Static):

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

        overview = Table.grid(padding=(0, 3), expand=True)
        overview.add_column(style="bold cyan")
        overview.add_column(style="white")

        overview.add_row("Symbol", snapshot.symbol)
        overview.add_row("Timeframe", snapshot.timeframe)
        overview.add_row("Market regime", market_state.regime.name)
        overview.add_row("Last price", f"{snapshot.close:.2f} PLN")
        overview.add_row("Analysis timestamp", str(snapshot.timestamp))

        overview_panel = Panel(
            overview,
            title="MARKET OVERVIEW",
            border_style="bright_blue"
        )

        # --------------------------------------------------
        # TREND
        # --------------------------------------------------

        trend_table = Table(expand=True)
        trend_table.add_column("Metric", style="cyan")
        trend_table.add_column("Value", justify="right")

        trend_table.add_row("Direction", trend.direction.name)
        trend_table.add_row("Strength", trend.strength.name)
        trend_table.add_row("ADX", f"{trend.adx_value:.2f}")
        trend_table.add_row("Bullish score", str(trend.bullish_score))
        trend_table.add_row("Bearish score", str(trend.bearish_score))

        # --------------------------------------------------
        # MOMENTUM
        # --------------------------------------------------

        momentum_table = Table(expand=True)
        momentum_table.add_column("Metric", style="cyan")
        momentum_table.add_column("Value", justify="right")

        momentum_table.add_row("Direction", momentum.direction.name)
        momentum_table.add_row("Strength", momentum.strength.name)
        momentum_table.add_row("RSI", f"{momentum.rsi_value:.2f}")
        momentum_table.add_row("MACD", f"{momentum.macd_value:.4f}")
        momentum_table.add_row(
            "MACD Signal",
            f"{momentum.macd_signal:.4f}"
        )
        momentum_table.add_row(
            "Momentum Score",
            str(momentum.momentum_score)
        )

        # --------------------------------------------------
        # VOLATILITY
        # --------------------------------------------------

        volatility_table = Table(expand=True)
        volatility_table.add_column("Metric", style="cyan")
        volatility_table.add_column("Value", justify="right")

        volatility_table.add_row("Level", volatility.level.name)
        volatility_table.add_row("ATR", f"{volatility.atr_value:.2f}")
        volatility_table.add_row(
            "ATR %",
            f"{volatility.atr_percentage:.2f}%"
        )
        volatility_table.add_row(
            "BB Width",
            f"{volatility.bb_width:.4f}"
        )
        volatility_table.add_row(
            "BB Position",
            f"{volatility.bb_position:.2f}"
        )

        # --------------------------------------------------
        # MOVING AVERAGES
        # --------------------------------------------------

        moving_average_table = Table(expand=True)
        moving_average_table.add_column("Metric", style="cyan")
        moving_average_table.add_column("Value", justify="right")

        ema_position = (
            "ABOVE" if snapshot.close > snapshot.ema_20
            else "BELOW" if snapshot.close < snapshot.ema_20
            else "AT"
        )

        sma_position = (
            "ABOVE" if snapshot.close > snapshot.sma_20
            else "BELOW" if snapshot.close < snapshot.sma_20
            else "AT"
        )

        moving_average_table.add_row(
            "EMA 20",
            f"{snapshot.ema_20:.2f} PLN"
        )

        moving_average_table.add_row(
            "SMA 20",
            f"{snapshot.sma_20:.2f} PLN"
        )

        moving_average_table.add_row(
            "Price vs EMA 20",
            ema_position
        )

        moving_average_table.add_row(
            "Price vs SMA 20",
            sma_position
        )


        # --------------------------------------------------
        # DIRECTIONAL INDICATORS
        # --------------------------------------------------

        dmi_table = Table(expand=True)
        dmi_table.add_column("Metric", style="cyan")
        dmi_table.add_column("Value", justify="right")

        dmi_difference = snapshot.plus_di - snapshot.minus_di

        dmi_table.add_row("+DI", f"{snapshot.plus_di:.2f}")
        dmi_table.add_row("-DI", f"{snapshot.minus_di:.2f}")
        dmi_table.add_row("DI Difference", f"{dmi_difference:.2f}")

        dmi_table.add_row(
            "Dominance",
            "BUYERS" if dmi_difference > 0
            else "SELLERS" if dmi_difference < 0
            else "NEUTRAL"
        )

        # --------------------------------------------------
        # MACD HISTOGRAM
        # --------------------------------------------------

        macd_histogram = momentum.macd_value - momentum.macd_signal

        macd_table = Table(expand=True)
        macd_table.add_column("Metric", style="cyan")
        macd_table.add_column("Value", justify="right")

        macd_table.add_row("MACD", f"{momentum.macd_value:.4f}")
        macd_table.add_row("Signal", f"{momentum.macd_signal:.4f}")
        macd_table.add_row("Histogram", f"{macd_histogram:.4f}")

        macd_table.add_row(
            "Momentum",
            "POSITIVE" if macd_histogram > 0
            else "NEGATIVE" if macd_histogram < 0
            else "NEUTRAL"
        )

        # --------------------------------------------------
        # MARKET CONDITIONS
        # --------------------------------------------------

        conditions_table = Table(expand=True)
        conditions_table.add_column("Metric", style="cyan")
        conditions_table.add_column("Value", justify="right")

        conditions = {
            "Trend": trend.direction.name,
            "Momentum": momentum.direction.name,
            "Volatility": volatility.level.name,
            "Market Structure": structure.direction.name,
        }

        bullish_count = sum(
            value == "BULLISH"
            for key, value in conditions.items()
            if key != "Volatility"
        )

        bearish_count = sum(
            value == "BEARISH"
            for key, value in conditions.items()
            if key != "Volatility"
        )

        if bullish_count > bearish_count:
            overall_bias = "BULLISH"
        elif bearish_count > bullish_count:
            overall_bias = "BEARISH"
        else:
            overall_bias = "MIXED"

        for metric, value in conditions.items():
            conditions_table.add_row(metric, value)

        conditions_table.add_row("Overall Bias", overall_bias)


        # --------------------------------------------------
        # BOLLINGER BANDS
        # --------------------------------------------------

        bb_table = Table(expand=True)
        bb_table.add_column("Metric", style="cyan")
        bb_table.add_column("Value", justify="right")

        bb_table.add_row("Upper Band", f"{snapshot.bb_upper:.2f} PLN")
        bb_table.add_row("Middle Band", f"{snapshot.bb_middle:.2f} PLN")
        bb_table.add_row("Lower Band", f"{snapshot.bb_lower:.2f} PLN")

        bb_table.add_row(
            "Price Position",
            "ABOVE UPPER" if snapshot.close > snapshot.bb_upper
            else "BELOW LOWER" if snapshot.close < snapshot.bb_lower
            else "INSIDE BANDS"
        )



        # --------------------------------------------------
        # VOLUME
        # --------------------------------------------------

        volume_table = Table(expand=True)
        volume_table.add_column("Metric", style="cyan")
        volume_table.add_column("Value", justify="right")

        volume_table.add_row("Level", volume.level.name)
        volume_table.add_row(
            "Current Volume",
            f"{volume.current_volume:,.0f}"
        )
        volume_table.add_row(
            "Average Volume",
            f"{volume.average_volume:,.0f}"
        )
        volume_table.add_row(
            "Volume Ratio",
            f"{volume.volume_ratio:.2f}"
        )

        # --------------------------------------------------
        # MARKET STRUCTURE
        # --------------------------------------------------

        structure_table = Table(expand=True)

        structure_table.add_column("Classification", style="cyan")
        structure_table.add_column("Price", justify="right")
        structure_table.add_column("Timestamp")

        structure_table.add_row(
            "Direction",
            structure.direction.name,
            "-"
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
                volatility_table,
                title="VOLATILITY",
                border_style="bright_blue"
            )
        )

        analysis_grid.add_row(
            Panel(
                volume_table,
                title="VOLUME ANALYSIS",
                border_style="bright_blue"
            ),
            Panel(
                levels_table,
                title="SUPPORT & RESISTANCE",
                border_style="bright_blue"
            ),
            Panel(
                moving_average_table,
                title="MOVING AVERAGES",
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
                dmi_table,
                title="DIRECTIONAL INDICATORS",
                border_style="bright_blue"
            ),
            Panel(
                macd_table,
                title="MACD HISTOGRAM",
                border_style="bright_blue"
            )
        )

        analysis_grid.add_row(
            Panel(
                conditions_table,
                title="MARKET CONDITIONS",
                border_style="bright_blue"
            ),
            Panel(
                bb_table,
                title="BOLLINGER BANDS",
                border_style="bright_blue"
            ),
            ""
        )

        # --------------------------------------------------
        # FINAL LAYOUT
        # --------------------------------------------------

        content = Group(
            overview_panel,
            analysis_grid
        )

        self.update(content)
