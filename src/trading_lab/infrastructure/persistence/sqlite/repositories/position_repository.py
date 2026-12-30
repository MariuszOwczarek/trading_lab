from trading_lab.infrastructure.persistence.sqlite.repositories.base_repository import BaseRepository
from trading_lab.domain.models.position import Position
from decimal import Decimal



class PositionRepository(BaseRepository):

    def save_positions(self, positions: dict[str, Position]) -> None:

        sql_select = """
            SELECT id
            FROM instruments
            WHERE symbol = ?;
        """

        sql = """
            INSERT INTO positions (
                instrument_id,
                quantity,
                average_entry_price
            )
            VALUES (?, ?, ?)
            ON CONFLICT(instrument_id)
            DO UPDATE SET
                quantity = excluded.quantity,
                average_entry_price = excluded.average_entry_price;
        """

        self._connection.execute("DELETE FROM positions")

        for symbol, position in positions.items():

            row = self._connection.execute(
                sql_select, (symbol,)
            ).fetchone()

            if row is None:
                raise ValueError(f"Instrument {symbol} not found")

            values = (
                row[0],
                position.quantity,
                str(position.average_entry_price)
            )

            self._connection.execute(sql, values)



    def get_positions(self) -> dict[str, Position]:

        sql_select = """
            SELECT
                instruments.symbol,
                positions.quantity,
                positions.average_entry_price
            FROM positions
            JOIN instruments
                ON positions.instrument_id = instruments.id;
        """

        cursor = self._connection.execute(sql_select)
        rows = cursor.fetchall()

        positions = {}

        for row in rows:
            positions[row[0]] = Position(
                symbol=row[0],
                quantity=row[1],
                average_entry_price=Decimal(row[2])
            )

        return positions