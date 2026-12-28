import sqlite3
from typing import Self
from pathlib import Path

class SQLiteConnection:

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connection: sqlite3.Connection | None = None


    def connect(self) -> sqlite3.Connection:

        path = Path(self.db_path)
        path.parent.mkdir(parents=True ,exist_ok=True)

        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)

        self.connection.execute("PRAGMA foreign_keys = ON")

        return self.connection


    def close(self):
        if self.connection is not None:
            self.connection.close()
        self.connection = None


    def __enter__(self) -> Self:
        self.connect()
        return self

    
    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()