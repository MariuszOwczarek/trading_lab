from decimal import Decimal
from dataclasses import dataclass
from trading_lab.domain.models.position import Position


@dataclass(slots=True)
class Portfolio:
    initial_capital: Decimal
    cash: Decimal
    positions: dict[str, Position]
    realized_pnl: Decimal = Decimal("0")


    def __post_init__(self):
        if not isinstance(self.initial_capital, Decimal):
            raise TypeError("Initial capital must be Decimal")
        
        if not self.initial_capital.is_finite() or self.initial_capital <= 0:
            raise ValueError("Initial capital must be finite and greater than zero")

        if not isinstance(self.cash, Decimal):
            raise TypeError("Cash must be Decimal")
        
        if not self.cash.is_finite() or self.cash < 0:
            raise ValueError("Cash must be finite and non-negative")

        if not isinstance(self.positions, dict):
            raise TypeError("Positions must be a dictionary")

        for symbol, position in self.positions.items():
            if not isinstance(symbol, str):
                raise TypeError("Position symbol must be a string")

            if not symbol.strip():
                raise ValueError("Position symbol cannot be empty")

            if not isinstance(position, Position):
                raise TypeError("Position value must be a Position instance")

            if position.symbol != symbol:
                raise ValueError("Position symbol must match dictionary key")

        if not isinstance(self.realized_pnl, Decimal):
            raise TypeError("Realized PnL must be Decimal")

        if not self.realized_pnl.is_finite():
            raise ValueError("Realized PnL must be finite")



    def buy(self, symbol: str, quantity: int, price: Decimal) -> None:

        if not isinstance(symbol, str):
            raise TypeError("Symbol must be a string")

        if not symbol.strip():
            raise ValueError("Symbol cannot be empty")

        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("Quantity must be an integer")

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        if not isinstance(price, Decimal):
            raise TypeError("Price must be Decimal")

        if not price.is_finite() or price <= 0:
            raise ValueError("Price must be finite and greater than zero")

        
        
        cost = quantity * price

        if cost > self.cash:
            raise ValueError("Not enough money available")
        

        if symbol not in self.positions:
            self.positions[symbol] = Position(symbol=symbol, quantity=quantity, average_entry_price=price)
        else:
            position = self.positions[symbol]
            new_average_price = (
                (position.quantity * position.average_entry_price)
                + (quantity * price)
            ) / (position.quantity + quantity)

            position.quantity += quantity
            position.average_entry_price = new_average_price
 
        self.cash -= cost
       




    def sell(self, symbol: str, quantity: int, price: Decimal) -> None:

        if not isinstance(symbol, str):
            raise TypeError("Symbol must be a string")

        if not symbol.strip():
            raise ValueError("Symbol cannot be empty")

        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("Quantity must be an integer")

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        if not isinstance(price, Decimal):
            raise TypeError("Price must be Decimal")

        if not price.is_finite() or price <= 0:
            raise ValueError("Price must be finite and greater than zero")

        if symbol not in self.positions:
            raise ValueError("No position for this symbol")

        position = self.positions[symbol]

        if quantity > position.quantity:
            raise ValueError("Not enough shares to sell")

        income = quantity * price
        realized_result = (
            price - position.average_entry_price
        ) * quantity

        self.realized_pnl += realized_result
        position.quantity -= quantity
        self.cash += income

        if position.quantity == 0:
            self.positions.pop(symbol)

        

    def get_unrealized_pnl(self, market_prices: dict[str, Decimal]) -> Decimal:
        pnl = Decimal("0")

        for symbol, position in self.positions.items():
            market_price = market_prices[symbol]

            result = (market_price - position.average_entry_price) * position.quantity
            pnl += result

        return pnl



    def calculate_equity(self, market_prices: dict[str, Decimal]) -> Decimal:
        equity = self.cash

        for symbol, position in self.positions.items():
            market_price = market_prices[symbol]
            equity += position.quantity * market_price

        return equity

