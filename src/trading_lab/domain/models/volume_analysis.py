from dataclasses import dataclass
from enum import Enum, auto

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
    

