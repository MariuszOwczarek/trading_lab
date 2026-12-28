import sqlite3

class DatabaseInitializer:
    def __init__(self, connection: sqlite3.Connection):
        self._connection = connection

    def create_tables(self) -> None:

        self._connection.executescript("""
            CREATE TABLE IF NOT EXISTS instruments (
                id INTEGER PRIMARY KEY,
                symbol TEXT NOT NULL,
                name TEXT,
                exchange TEXT NOT NULL,
                currency TEXT,
                sector TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                UNIQUE (symbol, exchange)
            );

            CREATE TABLE IF NOT EXISTS candles (
                id INTEGER PRIMARY KEY,
                instrument_id INTEGER NOT NULL,
                timeframe TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                open TEXT NOT NULL,
                high TEXT NOT NULL,
                low TEXT NOT NULL,
                close TEXT NOT NULL,
                volume INTEGER,
                FOREIGN KEY (instrument_id)
                    REFERENCES instruments(id),
                UNIQUE (instrument_id, timeframe, timestamp)
            );

            CREATE TABLE IF NOT EXISTS data_sync_runs (
                id INTEGER PRIMARY KEY,
                instrument_id INTEGER NOT NULL,
                timeframe TEXT NOT NULL,
                started_at TEXT NOT NULL,
                finished_at TEXT,
                status TEXT NOT NULL
                    CHECK (status IN ('SUCCESS', 'FAILED', 'PARTIAL')),
                records_count INTEGER NOT NULL DEFAULT 0,
                error_message TEXT,
                FOREIGN KEY (instrument_id)
                    REFERENCES instruments(id)
            );

            CREATE INDEX IF NOT EXISTS idx_sync_instrument_time
            ON data_sync_runs (
                instrument_id,
                timeframe,
                started_at DESC
            );

        """)

        self._connection.commit()