from trading_lab.domain.models.candle import Candle
from decimal import Decimal
from datetime import timezone, datetime

class DataCedarMapper:

    def map_to_candles(self, json_data: dict) -> list[Candle]:
        candles = []
        for record in json_data['data']:
            candle = self._convert_record(record)
            candles.append(candle)
        return self._sort_candles(candles)


    def _convert_record(self, record: dict) -> Candle:
        stock_symbol = record["symbol"]
        stock_timestamp = datetime.fromtimestamp(
            int(record["ts_ms"]) / 1000,
            tz=timezone.utc
        )
        stock_open = Decimal(str(record["open"]))
        stock_high = Decimal(str(record['high']))
        stock_low =  Decimal(str(record['low']))
        stock_close = Decimal(str(record['close']))
        stock_volume = int(record['volume']) if record['volume'] is not None else None

        return Candle(
            symbol = stock_symbol,
            timestamp = stock_timestamp,
            open = stock_open,
            high = stock_high,
            low = stock_low,
            close = stock_close,
            volume=stock_volume
        )

    def _sort_candles(self, candles: list[Candle]) -> list[Candle]:
        return sorted(candles, key=lambda candle: candle.timestamp)