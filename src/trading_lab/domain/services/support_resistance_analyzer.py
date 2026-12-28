from trading_lab.domain.models.swing_point import SwingPoint, SwingType
from trading_lab.domain.models.support_resistance import (
    SupportResistanceLevel,
    LevelType,
)
import math


class SupportResistanceAnalyzer:
    def __init__(self, tolerance_percentage: float = 1.0):

        if not isinstance(tolerance_percentage, (int, float)) or isinstance(tolerance_percentage, bool):
            raise TypeError("Tolerance percentage must be int or float")

        if not math.isfinite(tolerance_percentage):
            raise ValueError("Tolerance percentage must be finite")

        if tolerance_percentage <= 0:
            raise ValueError("Tolerance percentage must be greater than zero")

        self.tolerance_percentage = tolerance_percentage




    def build_levels(self, swings: list[SwingPoint]) -> list[SupportResistanceLevel]:

        if not swings:
            return []

        lows = []
        highs = []
        levels = []

        for swing in swings:
            if swing.swing_type == SwingType.LOW:
                lows.append(swing)
            elif swing.swing_type == SwingType.HIGH:
                highs.append(swing)

        lows_groups = self._group_swings(lows)
        highs_groups = self._group_swings(highs)


        for group in lows_groups:
            lows_level = self._build_level(group, LevelType.SUPPORT)
            levels.append(lows_level)

        for group in highs_groups:
            highs_level = self._build_level(group, LevelType.RESISTANCE)
            levels.append(highs_level)

        return levels

    def _group_swings(self, swings: list[SwingPoint]) -> list[list[SwingPoint]]:
        sorted_swings = sorted(swings, key=lambda swing: swing.price)
        groups = []
 
        for swing in sorted_swings:

            if not groups:
                groups.append([swing])
                continue

            current_group = groups[-1]
            average_price = sum(s.price for s in current_group) / len(current_group)
            difference = abs(swing.price - average_price) / average_price * 100

            if difference <= self.tolerance_percentage:
                current_group.append(swing)
            else:
                groups.append([swing])

        return groups



    def _build_level(self, group: list[SwingPoint], level_type: LevelType) -> SupportResistanceLevel:
        price = sum(swing.price for swing in group) / len(group)
        touches = len(group)
        first_seen = min(swing.timestamp for swing in group)
        last_seen = max(swing.timestamp for swing in group)
        return SupportResistanceLevel(
            price=price, 
            level_type=level_type, 
            touches=touches, 
            first_seen=first_seen, 
            last_seen=last_seen
        )