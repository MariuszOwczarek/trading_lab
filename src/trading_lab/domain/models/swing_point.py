from enum import Enum, auto
from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime


class SwingType(Enum):
    HIGH = auto()
    LOW = auto()


class SwingClassification(Enum):
    HH = auto()
    LH = auto()
    HL = auto()
    LL = auto()


@dataclass(frozen=True, slots=True)
class SwingPoint:
    swing_type: SwingType
    price: Decimal
    timestamp: datetime
    confirmed_at: datetime
    classification: SwingClassification | None = None


    def __post_init__(self):
        
        if not isinstance(self.swing_type, SwingType):
            raise TypeError("Swing type must be an instance of SwingType")

        if not isinstance(self.price, Decimal):
            raise TypeError("Price must be Decimal")

        if not self.price.is_finite():
            raise ValueError("Price must be finite")

        if self.price <= 0:
            raise ValueError("Price must be greater than zero")

        if not isinstance(self.timestamp, datetime):
            raise TypeError("Timestamp must be datetime")

        if not isinstance(self.confirmed_at, datetime):
            raise TypeError("Confirmed_at must be datetime")

        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("Timestamp must be timezone-aware")

        if self.confirmed_at.tzinfo is None or self.confirmed_at.utcoffset() is None:
            raise ValueError("Confirmed_at must be timezone-aware")

        if self.confirmed_at < self.timestamp:
            raise ValueError("Confirmed_at cannot be created before timestamp")

        if self.classification is not None:
            if not isinstance(self.classification, SwingClassification):
                raise TypeError("Classification must be SwingClassification or None")