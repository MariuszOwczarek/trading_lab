from dataclasses import dataclass
from decimal import Decimal



@dataclass(slots=True)
class Position:
    symbol: str
    quantity: int
    average_entry_price: Decimal

    def __post_init__(self):
        if not isinstance(self.symbol, str):
            raise TypeError("Symbol must be a string")
        if not self.symbol.strip():
            raise ValueError("Symbol cannot be empty")

        if not isinstance(self.quantity, int) or isinstance(self.quantity, bool):
            raise TypeError("Quantity must be an integer")
        if self.quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        if not isinstance(self.average_entry_price, Decimal):
            raise TypeError("Average entry price must be Decimal")
        if not self.average_entry_price.is_finite() or self.average_entry_price <= 0:
            raise ValueError("Average entry price must be finite and greater than zero")