from enum import Enum, auto
from dataclasses import dataclass
import math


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

    def __post_init__(self):
        
        if not isinstance(self.direction, TrendDirection):
            raise TypeError("direction must be a TrendDirection instance")

        if not isinstance(self.strength, TrendStrength):
            raise TypeError("strength must be a TrendStrength instance")

        if not isinstance(self.adx_value, (int, float)) or isinstance(self.adx_value, bool):
            raise TypeError("adx_value must be an int or float")

        if not math.isfinite(self.adx_value):
            raise ValueError("adx_value must be finite")

        if not 0 <= self.adx_value <= 100:
            raise ValueError("adx_value must be in range 0-100")

        if not isinstance(self.bullish_score, int) or isinstance(self.bullish_score, bool):
            raise TypeError("bullish_score must be an integer")

        if self.bullish_score < 0:
            raise ValueError("bullish_score cannot be negative")


        if not isinstance(self.bearish_score, int) or isinstance(self.bearish_score, bool):
            raise TypeError("bearish_score must be an integer")

        if self.bearish_score < 0:
            raise ValueError("bearish_score cannot be negative")