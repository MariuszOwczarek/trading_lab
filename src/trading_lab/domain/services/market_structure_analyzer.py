from trading_lab.domain.models.candle import Candle
from trading_lab.domain.models.swing_point import SwingPoint, SwingType, SwingClassification
from trading_lab.domain.models.market_structure_analysis import MarketStructureAnalysis, MarketStructureDirection
from dataclasses import replace
from datetime import datetime
import math

class MarketStructureAnalyzer:
    def __init__(self, lookback: int = 2, min_swing_percentage: float = 1.0):
        self.lookback = lookback
        self.min_swing_percentage = min_swing_percentage


        if not isinstance(lookback, int) or isinstance(lookback, bool):
            raise TypeError("Lookback must be an integer")

        if lookback < 1:
            raise ValueError("Lookback must be greater than zero")

        if isinstance(self.min_swing_percentage, bool) or not isinstance(self.min_swing_percentage, (int, float)):
            raise TypeError("Minimum swing percentage must be a number")

        if not math.isfinite(self.min_swing_percentage):
            raise ValueError("Minimum swing percentage must be finite")

        if self.min_swing_percentage <= 0:
            raise ValueError("Minimum swing percentage must be greater than zero")
        

    def detect_swing_high(self, candles: list[Candle]) -> list[SwingPoint]:

        swing_high = []

        for idx in range(self.lookback, len(candles) - self.lookback):
            current = candles[idx]

            left_highs = all(
                current.high > candles[i].high
                for i in range(idx - self.lookback, idx)
            )

            right_highs = all(
                current.high > candles[i].high
                for i in range(idx + 1, idx + self.lookback + 1)
            )

            if left_highs and right_highs:
                swing_high.append(
                    SwingPoint(
                        swing_type=SwingType.HIGH,
                        classification=None,
                        price=current.high,
                        timestamp=current.timestamp,
                        confirmed_at=candles[idx + self.lookback].timestamp
                    )
                )

        return swing_high


    def detect_swing_low(self, candles: list[Candle]) -> list[SwingPoint]:

        swing_low = []

        for idx in range(self.lookback, len(candles) - self.lookback):
            current = candles[idx]

            left_lows = all(
                current.low < candles[i].low
                for i in range(idx - self.lookback, idx)
            )

            right_lows = all(
                current.low < candles[i].low
                for i in range(idx + 1, idx + self.lookback + 1)
            )

            if left_lows and right_lows:
                swing_low.append(
                    SwingPoint(
                        swing_type=SwingType.LOW,
                        classification=None,
                        price=current.low,
                        timestamp=current.timestamp,
                        confirmed_at=candles[idx + self.lookback].timestamp
                    )
                )

        return swing_low


    def classify_swing_highs(self, swings_high: list[SwingPoint]):

        if not swings_high:
            return []

        classified_swings = []

        classified_swing = replace(
            swings_high[0],
            classification=None
        )

        classified_swings.append(classified_swing)

        reference_swing = swings_high[0]

        for idx in range(1, len(swings_high)):
            current = swings_high[idx]
            prev = reference_swing

            price_pct_diff = (
                abs(current.price - prev.price) / prev.price
            ) * 100

            if price_pct_diff >= self.min_swing_percentage:

                if current.price > prev.price:
                    classified_swing = replace(
                        current,
                        classification=SwingClassification.HH
                    )

                elif current.price < prev.price:
                    classified_swing = replace(
                        current,
                        classification=SwingClassification.LH
                    )

                else:
                    classified_swing = replace(
                        current,
                        classification=None
                    )

                reference_swing = current

            else:
                classified_swing = replace(
                    current,
                    classification=None
                )

            classified_swings.append(classified_swing)

        return classified_swings


    def classify_swing_lows(self, swings_low: list[SwingPoint]):

        if not swings_low:
            return []

        classified_swings = []

        classified_swing = replace(
            swings_low[0],
            classification=None
        )

        classified_swings.append(classified_swing)

        reference_swing = swings_low[0]

        for idx in range(1, len(swings_low)):
            current = swings_low[idx]
            prev = reference_swing

            price_pct_diff = (
                abs(current.price - prev.price) / prev.price
            ) * 100

            if price_pct_diff >= self.min_swing_percentage:

                if current.price > prev.price:
                    classified_swing = replace(
                        current,
                        classification=SwingClassification.HL
                    )

                elif current.price < prev.price:
                    classified_swing = replace(
                        current,
                        classification=SwingClassification.LL
                    )

                else:
                    classified_swing = replace(
                        current,
                        classification=None
                    )

                reference_swing = current

            else:
                classified_swing = replace(
                    current,
                    classification=None
                )

            classified_swings.append(classified_swing)

        return classified_swings

    def merge_and_sort_swings(self, swings_low: list[SwingPoint], swings_high: list[SwingPoint]) -> list[SwingPoint]:
        swings = [*swings_low, *swings_high]
        sorted_swings = sorted(swings, key=lambda swing: swing.timestamp)
        return sorted_swings


    def analyze(self, candles: list[Candle]) -> list[SwingPoint]:
        swing_lows = self.detect_swing_low(candles)
        swing_highs = self.detect_swing_high(candles)
        classified_lows = self.classify_swing_lows(swing_lows)
        classified_highs = self.classify_swing_highs(swing_highs)
        sorted_swings = self.merge_and_sort_swings(classified_lows, classified_highs)
        return sorted_swings


    def get_latest_swings(self, swings: list[SwingPoint]) -> dict[SwingClassification, list[SwingPoint]]:
        last_classification = {SwingClassification.HH: [],
                               SwingClassification.HL: [],
                               SwingClassification.LH: [],
                               SwingClassification.LL: [],
        }

        for swing in swings:
            if swing.classification is not None:
                last_classification[swing.classification].append(swing)

        for key, value in last_classification.items():
            last_classification[key] = value[-2:]

        return last_classification


    def determine_direction(self, swings: list[SwingPoint], as_of: datetime,) -> MarketStructureDirection:

        if as_of.tzinfo is None or as_of.utcoffset() is None:
            raise ValueError("as_of must be timezone-aware")

        confirmed_swings = [
            swing for swing in swings
            if swing.confirmed_at <= as_of
        ]

        highs = [
            swing for swing in confirmed_swings
            if swing.swing_type == SwingType.HIGH
            and swing.classification is not None
        ]

        lows = [
            swing for swing in confirmed_swings
            if swing.swing_type == SwingType.LOW
            and swing.classification is not None
        ]

        latest_highs = highs[-2:]
        latest_lows = lows[-2:]

        if len(latest_highs) < 2 or len(latest_lows) < 2:
            return MarketStructureDirection.UNCERTAIN

        high_classification = [
            swing.classification for swing in latest_highs
        ]

        low_classification = [
            swing.classification for swing in latest_lows
        ]

        if (
            all(c == SwingClassification.HH for c in high_classification)
            and all(c == SwingClassification.HL for c in low_classification)
        ):
            return MarketStructureDirection.BULLISH

        if (
            all(c == SwingClassification.LH for c in high_classification)
            and all(c == SwingClassification.LL for c in low_classification)
        ):
            return MarketStructureDirection.BEARISH

        return MarketStructureDirection.UNCERTAIN
        

    
    def build_analysis(self, sorted_swings: list[SwingPoint], as_of: datetime,) -> MarketStructureAnalysis:
        confirmed_swings = [
            swing for swing in sorted_swings
            if swing.confirmed_at <= as_of
        ]

        latest_swings = self.get_latest_swings(confirmed_swings)
        direction = self.determine_direction(confirmed_swings, as_of)

        return MarketStructureAnalysis(
            swings=confirmed_swings,
            latest_swings=latest_swings,
            direction=direction,
        )


