from decimal import Decimal
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo
from trading_lab.domain.models.order import Order, OrderStatus, OrderSide
from trading_lab.domain.models.portfolio import Portfolio
from trading_lab.domain.models.execution import Execution



class ExecutionEngine:
    def execute(self, order: Order, portfolio: Portfolio, execution_price: Decimal) -> Execution | None:

        if not isinstance(execution_price, Decimal):
            raise TypeError("Execution price must be Decimal")

        if not isinstance(order, Order):
            raise TypeError("Order must be Order instance")

        if not isinstance(portfolio, Portfolio):
            raise TypeError("Portfolio must be Portfolio instance")

        if not execution_price.is_finite() or execution_price <= 0:
            raise ValueError("Execution price must be finite and greater than zero")

        if order.status != OrderStatus.PENDING:
            return None

        execution = Execution(
            order_id=order.order_id,
            execution_id=str(uuid4()),
            symbol=order.symbol,
            side=order.side,
            quantity=order.quantity,
            price=execution_price,
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw"))
        )

        try:
            if order.side == OrderSide.BUY:
                portfolio.buy(
                    symbol=order.symbol,
                    quantity=order.quantity,
                    price=execution_price
                )

            elif order.side == OrderSide.SELL:
                portfolio.sell(
                    symbol=order.symbol,
                    quantity=order.quantity,
                    price=execution_price
                )

        except (ValueError, TypeError):
            return None

        return execution