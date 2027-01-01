from dataclasses import dataclass
from enum import Enum, auto
import math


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

    def __post_init__(self):

        if not isinstance(self.level, VolatilityLevel):
            raise TypeError("level must be VolatilityLevel")

        numeric_fields = (
            "atr_value",
            "atr_percentage",
            "bb_width",
            "bb_position",
        )

        for field_name in numeric_fields:
            value = getattr(self, field_name)

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise TypeError(f"{field_name} must be int or float")

            if not math.isfinite(value):
                raise ValueError(f"{field_name} must be finite")

            if field_name != "bb_position" and value < 0:
                raise ValueError(f"{field_name} cannot be negative")
