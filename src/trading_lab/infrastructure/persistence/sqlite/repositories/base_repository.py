import sqlite3

class BaseRepository:
    def __init__(self, connection: sqlite3.Connection):
        self._connection = connection