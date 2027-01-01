from trading_lab.domain.models.execution import Execution
from trading_lab.infrastructure.persistence.sqlite.repositories.base_repository import BaseRepository
from trading_lab.domain.models.order import OrderSide
from datetime import datetime
from decimal import Decimal

class ExecutionRepository(BaseRepository):
    
    def save_execution(self, execution: Execution) -> None:
        
        values_insert = (execution.execution_id, execution.order_id, execution.quantity, str(execution.price), execution.executed_at.isoformat())
        sql_insert = """
            INSERT INTO executions (
                execution_id,
                order_id,
                quantity,
                price,
                executed_at                
            )
            VALUES (?, ?, ?, ?, ?)
        """
        self._connection.execute(sql_insert, values_insert)



    def get_execution_by_id(self, execution_id: str) -> Execution | None:
        values = (execution_id,)
        sql_select = """
            SELECT
                e.execution_id,
                e.order_id,
                i.symbol,
                o.side,
                e.quantity,
                e.price,
                e.executed_at
            FROM executions e
            JOIN orders o ON e.order_id = o.order_id
            JOIN instruments i ON o.instrument_id = i.id
            WHERE e.execution_id = ?;
        """

        cursor = self._connection.execute(
            sql_select, values
        )
        row = cursor.fetchone()

        if row is None:
            return None
        
        return self._map_row_to_execution(row)



    def get_executions_by_order_id(self, order_id: int) -> list[Execution]:
        values = (order_id,)
        sql_select = """
            SELECT
                e.execution_id,
                e.order_id,
                i.symbol,
                o.side,
                e.quantity,
                e.price,
                e.executed_at
            FROM executions e
            JOIN orders o ON e.order_id = o.order_id
            JOIN instruments i ON o.instrument_id = i.id
            WHERE e.order_id = ?
            ORDER BY e.executed_at ASC;
        """

        cursor = self._connection.execute(
            sql_select, values
        )
        rows = cursor.fetchall()
       
        return [self._map_row_to_execution(row) for row in rows]



    def get_all_executions(self) -> list[Execution]:
        sql_select = """
            SELECT
                e.execution_id,
                e.order_id,
                i.symbol,
                o.side,
                e.quantity,
                e.price,
                e.executed_at
            FROM executions e
            JOIN orders o ON e.order_id = o.order_id
            JOIN instruments i ON o.instrument_id = i.id
            ORDER BY e.executed_at ASC;
        """

        cursor = self._connection.execute(
            sql_select,
        )
        rows = cursor.fetchall()
        
        return [self._map_row_to_execution(row) for row in rows]

    def _map_row_to_execution(self, row) -> Execution:
        return Execution(
            execution_id=str(row[0]),
            order_id=row[1],
            symbol=row[2],
            side=OrderSide(row[3]),
            quantity=row[4],
            price=Decimal(row[5]),
            executed_at=datetime.fromisoformat(row[6])
        )
