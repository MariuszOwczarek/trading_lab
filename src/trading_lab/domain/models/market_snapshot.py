from dataclasses import dataclass
from datetime import datetime
import math

@dataclass(frozen=True, slots=True)
class MarketSnapshot:
    symbol: str
    instrument_id: int
    timeframe: str
    timestamp: datetime
    close: float
    rsi: float
    adx: float
    macd: float
    macd_signal: float
    atr: float
    plus_di: float
    minus_di: float
    bb_middle: float
    bb_upper: float
    bb_lower: float
    ema_20: float
    sma_20: float
    volume: int
    volume_sma_20: float

    def __post_init__(self):

        numeric_fields = (
            "close", "rsi", "adx", "macd", "macd_signal",
            "atr", "plus_di", "minus_di",
            "bb_middle", "bb_upper", "bb_lower",
            "ema_20", "sma_20", "volume_sma_20"
        )

        for field_name in numeric_fields:
            value = getattr(self, field_name)

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise TypeError(f"{field_name} must be an int or float")

            if not math.isfinite(value):
                raise ValueError(f"{field_name} must be a finite number")

        
        if not 0 <= self.rsi <= 100:
            raise ValueError("RSI must be in range 0-100")

        if not 0 <= self.adx <= 100:
            raise ValueError("ADX must be in range 0-100")

        if self.atr < 0:
            raise ValueError("ATR cannot be negative")

        if not 0 <= self.plus_di <= 100:
            raise ValueError("PLUS_DI must be in range 0-100")

        if not 0 <= self.minus_di <= 100:
            raise ValueError("MINUS_DI must be in range 0-100")

        if self.close < 0:
            raise ValueError("Close price cannot be negative")

        if self.bb_middle < 0:
            raise ValueError("BB_MIDDLE cannot be negative")
        
        if self.bb_upper < self.bb_middle:
            raise ValueError("BB_UPPER cannot be less than BB_MIDDLE")

        if self.bb_lower > self.bb_middle:
            raise ValueError("BB_LOWER cannot be greater than BB_MIDDLE")

        if not isinstance(self.symbol, str):
            raise TypeError("Symbol must be a string")

        if not self.symbol.strip():
            raise ValueError("Symbol cannot be empty")
        

        if not isinstance(self.instrument_id, int) or isinstance(self.instrument_id, bool) or self.instrument_id <= 0:
            raise ValueError("instrument_id must be a positive integer")

        if not isinstance(self.timeframe, str):
            raise TypeError("Timeframe must be a string")

        if not self.timeframe.strip():
            raise ValueError("Timeframe cannot be empty")
        

        if not isinstance(self.timestamp, datetime):
            raise TypeError("Timestamp must be a datetime")

        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("Timestamp must be timezone-aware")

        if self.sma_20 < 0:
            raise ValueError("SMA_20 cannot be negative")

        if self.ema_20 < 0:
            raise ValueError("EMA_20 cannot be negative")

        if not isinstance(self.volume, int) or isinstance(self.volume, bool):
            raise ValueError("Volume must be an integer")

        if self.volume < 0:
            raise ValueError("Volume cannot be negative")

        if self.volume_sma_20 < 0:
            raise ValueError("Volume SMA 20 cannot be negative")