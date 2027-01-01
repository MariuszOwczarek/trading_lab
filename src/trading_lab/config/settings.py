from dotenv import load_dotenv
from decimal import Decimal
import os

load_dotenv()
api_key = os.getenv("DATACEDAR_API_KEY")

if not api_key:
    raise RuntimeError("Missing DATACEDAR_API_KEY environment variable")

INITIAL_CAPITAL = Decimal("10000")
RISK_PERCENTAGE = Decimal("1")

MARKET_DATA_SOURCE = "datacedar" # "json" / "datacedar"
MARKET_SYMBOL = "gpw:CDR"
MARKET_TIMEFRAME = "1D"

MARKET_THRESHOLDS = {

    # TREND
    "ADX": {
        "weak": Decimal("20"),
        "moderate": Decimal("25"),
        "strong": Decimal("40"),
    },

    # MOMENTUM
    "RSI": {
        "oversold": Decimal("30"),
        "weak_bearish": Decimal("40"),
        "neutral": Decimal("50"),
        "weak_bullish": Decimal("60"),
        "overbought": Decimal("70"),
    },

    # VOLATILITY
    "ATR_PERCENTAGE": {
        "very_low": Decimal("1"),
        "low": Decimal("2"),
        "normal": Decimal("3"),
        "high": Decimal("5"),
    },

    # VOLUME
    "VOLUME_RATIO": {
        "very_low": Decimal("0.5"),
        "low": Decimal("0.9"),
        "normal": Decimal("1.2"),
        "high": Decimal("2"),
    },

    # DIRECTIONAL INDICATORS
    "DI": {
        "minimum_difference": Decimal("5"),
    },

    # BOLLINGER BANDS
    "BB_POSITION": {
        "lower_zone": Decimal("0.2"),
        "middle": Decimal("0.5"),
        "upper_zone": Decimal("0.8"),
    },
}