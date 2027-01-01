from enum import Enum, auto
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


class SignalType(Enum):
    BUY = auto()
    HOLD = auto()
    SELL = auto()
    NO_TRADE = auto()



@dataclass(frozen=True, slots=True)
class TradingSignal:
    symbol: str
    signal_type: SignalType
    timestamp: datetime
    price: Decimal
    reason: str

    def __post_init__(self):

        if not isinstance(self.symbol, str):
            raise TypeError("Symbol must be string")
        
        if self.symbol.strip() == "":
            raise ValueError("Symbol cannot be empty")


        if not isinstance(self.signal_type, SignalType):
            raise TypeError("Signal Type must be SignalType instance")


        if not isinstance(self.timestamp, datetime):
            raise TypeError("Timestamp must be a Datetime instance")

        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("Timestamp must be timezone-aware")


        if not isinstance(self.price, Decimal):
            raise TypeError("Price must be Decimal")

        if not self.price.is_finite():
            raise ValueError("Price must be finite")

        if self.price <= 0:
            raise ValueError("Price must be greater than 0")

 
        if not isinstance(self.reason, str):
            raise TypeError("Reason must be string")
 
        if self.reason.strip() == "":
            raise ValueError("Reason cannot be empty")
 
 