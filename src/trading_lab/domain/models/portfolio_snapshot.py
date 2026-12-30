from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime


@dataclass(frozen=True, slots=True)
class PortfolioSnapshot:
    timestamp: datetime
    cash: Decimal
    positions_value: Decimal
    equity: Decimal
    realized_pnl: Decimal
    unrealized_pnl: Decimal


    def __post_init__(self) -> None:

        if not isinstance(self.timestamp, datetime):
            raise TypeError("timestamp must be a datetime")

        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")

        decimal_fields = (
            "cash",
            "positions_value",
            "equity",
            "realized_pnl",
            "unrealized_pnl",
        )

        for field_name in decimal_fields:
            value = getattr(self, field_name)

            if not isinstance(value, Decimal):
                raise TypeError(f"{field_name} must be a Decimal")

            if not value.is_finite():
                raise ValueError(f"{field_name} must be finite")

        non_negative_fields = ("cash", "positions_value", "equity")

        for field_name in non_negative_fields:
            if getattr(self, field_name) < 0:
                raise ValueError(f"{field_name} cannot be negative")

        if self.equity != self.cash + self.positions_value:
            raise ValueError("equity must equal cash + positions_value")