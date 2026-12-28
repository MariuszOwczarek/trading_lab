from trading_lab.domain.models.candle import Candle
from datetime import datetime

class CandleValidator:

    def __init__(self, candles: list[Candle]):
        self.candles = candles

    
    def validate(self) -> tuple[list[Candle], list[tuple[Candle, list[str]]]]:
        
        valid = []
        invalid = []

        for candle in self.candles:
            issues = [name for (name, value) in (
                ("open", candle.open),
                ("high", candle.high),
                ("low", candle.low),
                ("close", candle.close)
            ) if value is None]
        
            if issues:
                invalid.append((candle, issues))
            else:
                valid.append(candle)
        
        return valid, invalid

    
    def find_duplicates(self) -> list[datetime]:
        timestamps = set()
        duplicates = set()
        for candle in self.candles:
            if candle.timestamp in timestamps:
                duplicates.add(candle.timestamp)
            else:
                timestamps.add(candle.timestamp)
        return sorted(duplicates)

    
    def validate_order(self) -> bool:
        prev = None
        for candle in self.candles:
            if prev is not None:
                if candle.timestamp <= prev:
                    return False
            prev = candle.timestamp
        return True


    def run_validation(self):
        total = len(self.candles)
        valid, invalid = self.validate()
        duplicates = self.find_duplicates()
        is_ordered = self.validate_order()

        analysis_candles = []
        for candle in valid:
            if candle.timestamp not in duplicates:
                analysis_candles.append(candle)

        return {    
            "total": total,
            "valid_count": len(valid),
            "valid_candles": valid,
            "invalid_count": len(invalid),
            "invalid_candles": invalid,
            "duplicate_count": len(duplicates),
            "duplicates": duplicates,            
            "is_ordered": is_ordered,
            "analysis_count": len(analysis_candles),
            "analysis_candles": analysis_candles
        }
        