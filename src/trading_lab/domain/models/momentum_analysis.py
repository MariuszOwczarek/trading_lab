from dataclasses import dataclass
from enum import Enum, auto
import math


class MomentumDirection(Enum):
    BULLISH = auto()
    BEARISH = auto()
    NEUTRAL = auto()
    UNCERTAIN = auto()

class MomentumStrength(Enum):
    WEAK = auto()
    MODERATE = auto()
    STRONG = auto()


@dataclass(frozen=True, slots=True)
class MomentumAnalysis:
    direction: MomentumDirection
    strength: MomentumStrength
    rsi_value: float
    macd_value: float
    macd_signal: float
    momentum_score: int
    
    def __post_init__(self):

        # Enum validation
        if not isinstance(self.direction, MomentumDirection):
            raise TypeError("direction must be a MomentumDirection instance")

        if not isinstance(self.strength, MomentumStrength):
            raise TypeError("strength must be a MomentumStrength instance")

        # Numeric fields validation
        numeric_fields = (
            "rsi_value",
            "macd_value",
            "macd_signal",
        )

        for field_name in numeric_fields:
            value = getattr(self, field_name)

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise TypeError(f"{field_name} must be an int or float")

            if not math.isfinite(value):
                raise ValueError(f"{field_name} must be finite")

        # RSI validation
        if not 0 <= self.rsi_value <= 100:
            raise ValueError("rsi_value must be in range 0-100")

        # Momentum score validation
        if not isinstance(self.momentum_score, int) or isinstance(self.momentum_score, bool):
            raise TypeError("momentum_score must be an integer")

        if self.momentum_score < 0:
            raise ValueError("momentum_score cannot be negative")