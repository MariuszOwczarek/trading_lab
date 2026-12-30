
from decimal import Decimal

from trading_lab.config.settings import MARKET_THRESHOLDS


class KPIInterpreter:

    @staticmethod
    def _decimal(value) -> Decimal:
        return Decimal(str(value))

    def interpret_adx(self, value):
        value = self._decimal(value)
        thresholds = MARKET_THRESHOLDS["ADX"]

        if value < thresholds["weak"]:
            return "WEAK", "< 20"

        if value < thresholds["moderate"]:
            return "MODERATE", "20–25"

        if value < thresholds["strong"]:
            return "STRONG", "25–40"

        return "VERY STRONG", ">= 40"

    def interpret_rsi(self, value):
        value = self._decimal(value)
        thresholds = MARKET_THRESHOLDS["RSI"]

        if value < thresholds["oversold"]:
            return "OVERSOLD", "< 30"

        if value < thresholds["weak_bearish"]:
            return "BEARISH", "30–40"

        if value < thresholds["weak_bullish"]:
            return "NEUTRAL", "40–60"

        if value < thresholds["overbought"]:
            return "BULLISH", "60–70"

        return "OVERBOUGHT", ">= 70"

    def interpret_atr_percentage(self, value):
        value = self._decimal(value)
        thresholds = MARKET_THRESHOLDS["ATR_PERCENTAGE"]

        if value < thresholds["very_low"]:
            return "VERY LOW", "< 1%"

        if value < thresholds["low"]:
            return "LOW", "1–2%"

        if value < thresholds["normal"]:
            return "NORMAL", "2–3%"

        if value < thresholds["high"]:
            return "HIGH", "3–5%"

        return "VERY HIGH", ">= 5%"

    def interpret_volume_ratio(self, value):
        value = self._decimal(value)
        thresholds = MARKET_THRESHOLDS["VOLUME_RATIO"]

        if value < thresholds["very_low"]:
            return "VERY LOW", "< 0.5"

        if value < thresholds["low"]:
            return "LOW", "0.5–0.9"

        if value < thresholds["normal"]:
            return "NORMAL", "0.9–1.2"

        if value < thresholds["high"]:
            return "HIGH", "1.2–2.0"

        return "VERY HIGH", ">= 2.0"

    def interpret_di(self, plus_di, minus_di):
        difference = (
            self._decimal(plus_di) - self._decimal(minus_di)
        )

        threshold = MARKET_THRESHOLDS["DI"]["minimum_difference"]

        if difference > threshold:
            return "BUYERS", f"> +{threshold}"

        if difference < -threshold:
            return "SELLERS", f"< -{threshold}"

        return "NO DOMINANCE", f"-{threshold} to +{threshold}"

    def interpret_bb_position(self, value):
        value = self._decimal(value)
        thresholds = MARKET_THRESHOLDS["BB_POSITION"]

        if value < thresholds["lower_zone"]:
            return "LW. ZONE", "< 0.2"

        if value < thresholds["upper_zone"]:
            return "MID ZONE", "0.2–0.8"

        return "UP. ZONE", ">= 0.8"

    @staticmethod
    def interpret_macd(macd, signal):
        difference = (
            KPIInterpreter._decimal(macd)
            - KPIInterpreter._decimal(signal)
        )

        if difference > 0:
            return "POSITIVE", "MACD > Signal"

        if difference < 0:
            return "NEGATIVE", "MACD < Signal"

        return "NEUTRAL", "MACD = Signal"

    @staticmethod
    def interpret_moving_average(price, average):
        price = KPIInterpreter._decimal(price)
        average = KPIInterpreter._decimal(average)

        if price > average:
            return "ABOVE", "Price > Average"

        if price < average:
            return "BELOW", "Price < Average"

        return "AVERAGE", "Price = Average"
