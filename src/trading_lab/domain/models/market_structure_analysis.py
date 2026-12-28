from dataclasses import dataclass
from trading_lab.domain.models.swing_point import SwingPoint, SwingType, SwingClassification
from enum import Enum, auto


class MarketStructureDirection(Enum):
    BULLISH = auto()
    BEARISH = auto()
    SIDEWAYS = auto()
    UNCERTAIN = auto()


@dataclass(frozen=True, slots=True)
class MarketStructureAnalysis:
    swings: list[SwingPoint]
    latest_swings: dict[SwingClassification, SwingPoint | None]
    direction: MarketStructureDirection