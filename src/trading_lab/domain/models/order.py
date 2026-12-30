from enum import Enum
from dataclasses import dataclass
from datetime import datetime



class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(Enum):
    PENDING = "PENDING"
    FILLED = "FILLED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


@dataclass (slots=True)
class Order:
    order_id: int
    symbol:	str
    side: OrderSide
    quantity: int
    created_at: datetime
    status:	OrderStatus = OrderStatus.PENDING



    def __post_init__(self):
        if not isinstance(self.order_id, int) or isinstance(self.order_id, bool):
            raise TypeError("Order ID must be an integer")

        if self.order_id <= 0:
            raise ValueError("Order ID must be greater than zero")
        
        if not isinstance(self.symbol, str):
            raise TypeError("Symbol must be a string")

        if not self.symbol.strip():
            raise ValueError("Symbol cannot be empty")

        if not isinstance(self.side, OrderSide):
            raise TypeError("Side must be an OrderSide")

        if not isinstance(self.quantity, int) or isinstance(self.quantity, bool):
            raise TypeError("Quantity must be an integer")

        if self.quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        if not isinstance(self.created_at, datetime):
            raise TypeError("Created at must be a datetime")

        if self.created_at.tzinfo is None or self.created_at.utcoffset() is None:
            raise ValueError("Created at must be timezone-aware")

        if not isinstance(self.status, OrderStatus):
            raise TypeError("Status must be an OrderStatus")
