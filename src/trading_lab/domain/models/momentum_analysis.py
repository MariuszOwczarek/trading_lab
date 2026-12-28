from dataclasses import dataclass
from enum import Enum, auto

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
    
