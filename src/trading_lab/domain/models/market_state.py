from enum import Enum, auto
from dataclasses import dataclass
from datetime import datetime


class MarketRegime(Enum):
    TRENDING = auto()
    RANGING = auto()
    UNCERTAIN = auto()


@dataclass(frozen=True, slots=True)
class MarketState:
    regime: MarketRegime
    timestamp: datetime

    def __post_init__(self):

        if not isinstance(self.regime, MarketRegime):
            raise TypeError("Regime must be a MarketRegime instance")

        if not isinstance(self.timestamp, datetime):
            raise TypeError("Timestamp must be a datetime instance")

        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("Timestamp must be timezone-aware")