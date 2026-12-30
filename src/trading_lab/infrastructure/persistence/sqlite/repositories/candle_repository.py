from trading_lab.infrastructure.persistence.sqlite.repositories.base_repository import BaseRepository
from trading_lab.domain.models.candle import Candle
from datetime import datetime, timezone
from decimal import Decimal

class CandleRepository(BaseRepository):

    def _candle_to_row(self, instrument_id, candle, timeframe):
        return (
            instrument_id,
            timeframe,
            candle.timestamp.isoformat(),
            str(candle.open),
            str(candle.high),
            str(candle.low),
            str(candle.close),
            candle.volume
        )

    def save_candles(self, instrument_id: int, candles: list[Candle], timeframe: str) -> int:

        values = [self._candle_to_row(instrument_id ,candle, timeframe) for candle in candles]
        sql = """ INSERT INTO candles (
                    instrument_id,
                    timeframe,
                    timestamp,
                    open,
                    high,
                    low,
                    close,
                    volume
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (instrument_id, timeframe, timestamp)
                DO UPDATE SET
                    open = excluded.open,
                    high = excluded.high,
                    low = excluded.low,
                    close = excluded.close,
                    volume = excluded.volume;
        """
        
        try:
            self._connection.executemany(sql, values)
            self._connection.commit()
        except Exception:
            self._connection.rollback()
            raise

    def get_candles(self, instrument_id: int, timeframe: str) -> list[Candle]:
        values = (instrument_id, timeframe)
        sql = """
            SELECT
                i.symbol,
                c.timestamp,
                c.open,
                c.high,
                c.low,
                c.close,
                c.volume
            FROM candles AS c
            JOIN instruments AS i
                ON c.instrument_id = i.id
            WHERE c.instrument_id = ?
            AND c.timeframe = ?
            ORDER BY c.timestamp ASC
        """

        cursor = self._connection.execute(sql, values)
        rows = cursor.fetchall()

        list_candles = [self._row_to_candle(row) for row in rows]
        return list_candles

    def _row_to_candle(self, row) -> Candle:
        symbol, timestamp, open_, high, low, close, volume = row
        symbol = str(symbol)
        timestamp = datetime.fromisoformat(timestamp)
        open_ = Decimal(str(open_))
        high = Decimal(str(high))
        low = Decimal(str(low))
        close = Decimal(str(close))
        volume = int(volume) if volume is not None else None

        return Candle(symbol=symbol,
                      timestamp=timestamp,
                      open=open_,
                      high=high,
                      low=low,
                      close=close,
                      volume=volume)

    def get_next_candle(self, instrument_id: int, timeframe: str, after: datetime)-> Candle | None:

        sql = """
            SELECT
                i.symbol,
                c.timestamp,
                c.open,
                c.high,
                c.low,
                c.close,
                c.volume
            FROM candles AS c
            JOIN instruments AS i
                ON c.instrument_id = i.id
            WHERE c.instrument_id = ?
            AND c.timeframe = ?
            AND c.timestamp > ?
            ORDER BY c.timestamp ASC
            LIMIT 1
        """

        after_utc = after.astimezone(timezone.utc).isoformat()

        cursor = self._connection.execute(
            sql,
            (instrument_id, timeframe, after_utc)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return self._row_to_candle(row)