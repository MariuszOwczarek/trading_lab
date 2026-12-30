from trading_lab.domain.models.order import Order
from trading_lab.infrastructure.persistence.sqlite.repositories.base_repository import BaseRepository
from trading_lab.domain.models.order import OrderStatus, OrderSide
from datetime import datetime

class OrderRepository(BaseRepository):

    def save_order(self, order: Order) -> None:
        
        values_select = (order.symbol,)
        
        sql_select = """
            SELECT id
            FROM instruments
            WHERE symbol = ?;
        """

        sql_insert = """
            INSERT INTO orders (
                order_id,
                instrument_id,
                side,
                quantity,
                created_at,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """

        try:
            cursor = self._connection.execute(sql_select, values_select)
            row = cursor.fetchone()

            if row is None:
                raise ValueError(f"Instrument {order.symbol} not found")

            instrument_id = row[0]

            values_insert = (
                order.order_id,
                instrument_id,
                order.side.value,
                order.quantity,
                order.created_at.isoformat(),
                order.status.value
            )


            self._connection.execute(sql_insert, values_insert)
            self._connection.commit()

        except Exception:
            self._connection.rollback()
            raise



    def get_pending_orders(self):
        sql_select = """
            SELECT
                orders.order_id,
                instruments.symbol,
                orders.side,
                orders.quantity,
                orders.created_at,
                orders.status
            FROM orders
            JOIN instruments
                ON orders.instrument_id = instruments.id
            WHERE orders.status = ?;
        """

        cursor = self._connection.execute(
            sql_select,
            (OrderStatus.PENDING.value,)
        )
        rows = cursor.fetchall()

        list_orders = []
        for row in rows:
            order = Order(
                order_id=row[0],
                symbol=row[1],
                side=OrderSide(row[2]),
                quantity=row[3],
                created_at=datetime.fromisoformat(row[4]),
                status=OrderStatus(row[5])
            )
            list_orders.append(order)
        
        return list_orders



    def get_order_by_id(self, order_id: int) -> Order | None:
        values = (order_id,)
        sql_select = """
            SELECT
                orders.order_id,
                instruments.symbol,
                orders.side,
                orders.quantity,
                orders.created_at,
                orders.status
            FROM orders
            JOIN instruments
                ON orders.instrument_id = instruments.id
            WHERE orders.order_id = ?;
        """

        cursor = self._connection.execute(
            sql_select, values
        )
        row = cursor.fetchone()

        if row is None:
            return None
        
        return Order(
            order_id=row[0],
            symbol=row[1],
            side=OrderSide(row[2]),
            quantity=row[3],
            created_at=datetime.fromisoformat(row[4]),
            status=OrderStatus(row[5])
        )



    def update_status(self, order_id: int, status: OrderStatus):
        values = (status.value, order_id)
       
        sql_update = """
            UPDATE orders
            SET status = ?
            WHERE order_id = ?;
        """

        try:
            cursor = self._connection.execute(sql_update, values)

            if cursor.rowcount == 0:
                raise ValueError(f"Order {order_id} not found")

        except Exception:
            raise