from dataclasses import dataclass
from enum import Enum, auto
import math


class VolumeLevel(Enum):
    VERY_LOW = auto()
    LOW = auto()
    NORMAL = auto()
    HIGH = auto()
    VERY_HIGH = auto()

@dataclass(frozen=True, slots=True)
class VolumeAnalysis:
    level: VolumeLevel
    current_volume: int
    average_volume: float
    volume_ratio: float
    

    def __post_init__(self):

        if not isinstance(self.level, VolumeLevel):
            raise TypeError("level must be a VolumeLevel instance")

        if not isinstance(self.current_volume, int) or isinstance(self.current_volume, bool):
            raise TypeError("current_volume must be an integer")

        if self.current_volume < 0:
            raise ValueError("current_volume cannot be negative")

        numeric_fields = ("average_volume", "volume_ratio")

        for field_name in numeric_fields:
            value = getattr(self, field_name)

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise TypeError(f"{field_name} must be an int or float")

            if not math.isfinite(value):
                raise ValueError(f"{field_name} must be finite")

            if value < 0:
                raise ValueError(f"{field_name} cannot be negative")