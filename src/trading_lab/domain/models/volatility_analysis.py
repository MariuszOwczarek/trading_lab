from dataclasses import dataclass
from enum import Enum, auto

class VolatilityLevel(Enum):
    VERY_LOW = auto()
    LOW = auto()
    NORMAL = auto()
    HIGH = auto()
    VERY_HIGH = auto()


@dataclass(frozen=True, slots=True)
class VolatilityAnalysis:
    level: VolatilityLevel
    atr_value: float
    atr_percentage: float
    bb_width: float
    bb_position: float