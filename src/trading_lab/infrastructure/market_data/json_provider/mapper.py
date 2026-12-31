from trading_lab.domain.models.candle import Candle
from datetime import datetime
from decimal import Decimal


class JsonMarketDataMapper:
    def __init__(self, raw_data: list[dict]) -> None:
        self.raw_data = raw_data

    def _convert_record(self, row: dict) -> Candle:
        candle = Candle(
            symbol=str(row["symbol"]),
            timestamp=datetime.fromisoformat(row["timestamp"]),
            open=Decimal(str(row["open"])),
            high=Decimal(str(row["high"])),
            low=Decimal(str(row["low"])),
            close=Decimal(str(row["close"])),
            volume=int(row["volume"])
        )
        return candle



    def _sort_candles(self, candles: list[Candle]) -> list[Candle]:
        return sorted(candles, key=lambda candle: candle.timestamp)



    def map_data_to_candles(self, symbol: str, timeframe: str) -> list[Candle]:
        candles = []
        for row in self.raw_data:
            if row["symbol"] == symbol and row["timeframe"] == timeframe:
                candle = self._convert_record(row)
                candles.append(candle)
        return self._sort_candles(candles)