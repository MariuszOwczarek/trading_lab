from dataclasses import dataclass
from enum import Enum, auto
from decimal import Decimal
from datetime import datetime


class LevelType(Enum):
    SUPPORT = auto()
    RESISTANCE = auto()


@dataclass(frozen=True, slots=True)
class SupportResistanceLevel:
    price: Decimal
    level_type: LevelType
    touches: int
    first_seen: datetime
    last_seen: datetime

    def __post_init__(self):

        if not isinstance(self.price, Decimal):
            raise TypeError("Price must be Decimal")
        

        if not self.price.is_finite():
            raise ValueError("Price must be finite")
    
        
        if not self.price > 0:
            raise ValueError("Price must be greater than 0")

    

        if not isinstance(self.level_type, LevelType):
            raise TypeError("Level Type must be LevelType instance")



        if not isinstance(self.touches, int) or isinstance(self.touches, bool):
            raise TypeError("Touches must be Int")
        
        if not self.touches > 0:
            raise ValueError("Touches must be greater than 0")


        if not isinstance(self.last_seen, datetime):
             raise TypeError("Lastseen must be Datetime Type")

        if not isinstance(self.first_seen, datetime):
            raise TypeError("First seen must be Datetime Type")

        if self.first_seen.utcoffset() is None:
            raise ValueError("First Seen must be timezone-aware")

        if self.last_seen.utcoffset() is None:
            raise ValueError("Last Seen must be timezone-aware")

        if self.last_seen < self.first_seen:
            raise ValueError("Last Seen must not be earlier than First Seen")
        