from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Candle:
    symbol: str
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int | None

    def __post_init__(self):

        prices = {
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
        }

        for name, price in prices.items():
            if not isinstance(price, Decimal):
                raise TypeError("Prices must be Decimal")

            if not price.is_finite() or price < 0:
                raise ValueError(f"Invalid {name} price")


        if not isinstance(self.symbol, str):
            raise TypeError("Symbol must be String")
        
        if not self.symbol.strip() :
            raise ValueError("Symbol cannot be empty")


        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("Timestamp must be timezone-aware")


        if self.volume is not None:
            if isinstance(self.volume, bool) or not isinstance(self.volume, int):
                raise TypeError("Volume must be an integer or None")

        if self.volume is not None and self.volume < 0:
            raise ValueError("Volume must be >= 0")


        if self.high < max(self.open, self.close):
            raise ValueError("High cannot be lt Open / Close ")

        if self.low > min(self.open, self.close):
            raise ValueError("Low cannot be greater than Open / Close")