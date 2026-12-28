from trading_lab.infrastructure.persistence.sqlite.repositories.base_repository import BaseRepository


class InstrumentRepository(BaseRepository):
    
    def save_instrument(self, symbol: str, name: str, exchange: str, currency: str, sector: str | None = None) -> int:
        values = (symbol, name, exchange, currency, sector)
        sql = """ INSERT INTO instruments (
                            symbol,
                            name,
                            exchange,
                            currency,
                            sector
                        )
                        VALUES (?, ?, ?, ?, ?)
                        ON CONFLICT (symbol, exchange) 
                        DO UPDATE SET
                            name = excluded.name,
                            currency = excluded.currency,
                            sector = excluded.sector;
        """
        
        try:
            self._connection.execute(sql, values)
            self._connection.commit()
            row = self._connection.execute(
                "SELECT id FROM instruments WHERE symbol = ? AND exchange = ?",
                (symbol, exchange)
            ).fetchone()

            if row is None:
                raise RuntimeError("Instrument not found after insert")

            instrument_id = row[0]
            return instrument_id
        
        except Exception:
            self._connection.rollback()
            raise

