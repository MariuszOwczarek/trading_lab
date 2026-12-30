from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from trading_lab.domain.models.order import OrderSide



@dataclass(frozen=True, slots=True)
class Execution:
    order_id: int
    execution_id: str    
    symbol: str
    side: OrderSide
    quantity: int
    price: Decimal
    executed_at: datetime

    
    def __post_init__(self):
        
        if not isinstance(self.order_id, int) or isinstance(self.order_id, bool):
            raise TypeError("Order ID must be an integer")
        
        if self.order_id <= 0:
            raise ValueError("Order ID must be greater than zero")

        if not isinstance(self.execution_id, str):
            raise TypeError("Execution ID must be a string")
        
        if not self.execution_id.strip():
            raise ValueError("Execution ID cannot be empty")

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

        if not isinstance(self.price, Decimal):
            raise TypeError("Price must be Decimal")
        
        if not self.price.is_finite() or self.price <= 0:
            raise ValueError("Price must be finite and greater than zero")

        if not isinstance(self.executed_at, datetime):
            raise TypeError("Executed at must be a datetime")
        
        if self.executed_at.tzinfo is None or self.executed_at.utcoffset() is None:
            raise ValueError("Executed at must be timezone-aware")