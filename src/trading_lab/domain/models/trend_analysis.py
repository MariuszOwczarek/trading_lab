from enum import Enum, auto
from dataclasses import dataclass


class TrendDirection(Enum):
    BULLISH = auto()
    BEARISH = auto()
    SIDEWAYS = auto()
    UNCERTAIN = auto()


class TrendStrength(Enum):
    WEAK = auto()
    MODERATE = auto()
    STRONG = auto()
    VERY_STRONG = auto()


@dataclass(frozen=True, slots=True)
class TrendAnalysis:
    direction: TrendDirection
    strength: TrendStrength
    adx_value: float
    bullish_score: int
    bearish_score: int
