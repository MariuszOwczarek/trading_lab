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
    latest_swings: dict[SwingClassification, list[SwingPoint]]
    direction: MarketStructureDirection


    def __post_init__(self):

        if not isinstance(self.swings, list):
            raise TypeError("swings must be a list")

        if not all(isinstance(swing, SwingPoint) for swing in self.swings):
            raise TypeError("swings must contain only SwingPoint instances")

        if not isinstance(self.latest_swings, dict):
            raise TypeError("latest_swings must be a dict")

        for classification, points in self.latest_swings.items():

            if not isinstance(classification, SwingClassification):
                raise TypeError("latest_swings keys must be SwingClassification")

            if not isinstance(points, list):
                raise TypeError("latest_swings values must be lists")

            for point in points:
                if not isinstance(point, SwingPoint):
                    raise TypeError("latest_swings must contain SwingPoint instances")

                if point.classification != classification:
                    raise ValueError(
                        "SwingPoint classification must match dictionary key"
                    )

        if not isinstance(self.direction, MarketStructureDirection):
            raise TypeError("direction must be MarketStructureDirection")
