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

            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY,
                instrument_id INTEGER NOT NULL,
                side TEXT NOT NULL
                    CHECK (side IN ('BUY', 'SELL')),
                quantity INTEGER NOT NULL
                    CHECK (quantity > 0),
                created_at TEXT NOT NULL,
                status TEXT NOT NULL
                    CHECK (status IN ('PENDING', 'FILLED', 'REJECTED', 'CANCELLED')),
                FOREIGN KEY (instrument_id)
                    REFERENCES instruments(id)
            );

            CREATE INDEX IF NOT EXISTS idx_orders_status_created
            ON orders (status, created_at);


            CREATE TABLE IF NOT EXISTS executions (
                execution_id TEXT PRIMARY KEY,
                order_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL
                    CHECK (quantity > 0),
                price TEXT NOT NULL,
                executed_at TEXT NOT NULL,
                FOREIGN KEY (order_id)
                    REFERENCES orders(order_id)
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_executions_order
            ON executions(order_id);
            

            CREATE TABLE IF NOT EXISTS portfolio (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                initial_capital TEXT NOT NULL,
                cash TEXT NOT NULL,
                realized_pnl TEXT NOT NULL DEFAULT '0',
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS positions (
                instrument_id INTEGER PRIMARY KEY,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                average_entry_price TEXT NOT NULL,
                FOREIGN KEY (instrument_id)
                    REFERENCES instruments(id)
            );

            CREATE TABLE IF NOT EXISTS portfolio_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                cash TEXT NOT NULL,
                positions_value TEXT NOT NULL,
                equity TEXT NOT NULL,
                realized_pnl TEXT NOT NULL,
                unrealized_pnl TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_portfolio_snapshots_timestamp
            ON portfolio_snapshots(timestamp DESC);

            CREATE TABLE IF NOT EXISTS decisions (
                decision_id INTEGER PRIMARY KEY,
                instrument_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                market_timestamp TEXT NOT NULL,
                signal TEXT NOT NULL CHECK(signal IN ('BUY', 'SELL', 'HOLD', 'NO_TRADE')),
                market_regime TEXT NOT NULL,
                reason TEXT NOT NULL,
                risk_approved INTEGER NOT NULL CHECK(risk_approved IN (0, 1)),
                risk_reason TEXT NOT NULL,
                FOREIGN KEY(instrument_id) REFERENCES instruments(id)
            );

            CREATE INDEX IF NOT EXISTS idx_decisions_symbol_timestamp
            ON decisions(instrument_id, timestamp DESC);

            CREATE UNIQUE INDEX IF NOT EXISTS idx_decisions_instrument_market_time
            ON decisions(instrument_id, market_timestamp);

        """)

        self._connection.commit()