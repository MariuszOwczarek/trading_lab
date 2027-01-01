from dataclasses import dataclass
from enum import Enum, auto
from datetime import datetime

class DecisionSignal(Enum):
    BUY = auto()
    SELL = auto()
    HOLD = auto()
    NO_TRADE = auto()


@dataclass(frozen=True, slots=True)
class Decision:
    decision_id: int
    symbol: str
    timestamp: datetime
    market_timestamp: datetime
    signal: DecisionSignal
    market_regime: str
    reason: str
    risk_approved: bool
    risk_reason: str

    def __post_init__(self):
        if not isinstance(self.decision_id, int) or isinstance(self.decision_id, bool):
            raise TypeError("decision_id must be an integer")

        if self.decision_id <= 0:
            raise ValueError("decision_id must be greater than 0")

        if not isinstance(self.symbol, str):
            raise TypeError("symbol must be a string")

        if not self.symbol.strip():
            raise ValueError("symbol cannot be empty")

        if not isinstance(self.timestamp, datetime):
            raise TypeError("timestamp must be a datetime")

        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")


        if not isinstance(self.market_timestamp, datetime):
            raise TypeError("market_timestamp must be a datetime")


        if self.market_timestamp.tzinfo is None or self.market_timestamp.utcoffset() is None:
            raise ValueError("market_timestamp must be timezone-aware")


        if not isinstance(self.signal, DecisionSignal):
            raise TypeError("signal must be a DecisionSignal")

        if not isinstance(self.market_regime, str):
            raise TypeError("market_regime must be a string")

        if not self.market_regime.strip():
            raise ValueError("market_regime cannot be empty")

        if not isinstance(self.reason, str):
            raise TypeError("reason must be a string")

        if not self.reason.strip():
            raise ValueError("reason cannot be empty")

        if not isinstance(self.risk_approved, bool):
            raise TypeError("risk_approved must be a boolean")

        if not isinstance(self.risk_reason, str):
            raise TypeError("risk_reason must be a string")

        if not self.risk_reason.strip():
            raise ValueError("risk_reason cannot be empty")