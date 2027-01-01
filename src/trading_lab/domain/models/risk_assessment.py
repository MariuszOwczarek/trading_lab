from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class RiskAssessment:
    approved: bool
    risk_amount: Decimal
    position_size: int
    stop_loss: Decimal | None
    reason: str

    def __post_init__(self):
        
        if not isinstance(self.approved, bool):
            raise TypeError("approved must be bool")

        if not isinstance(self.risk_amount, Decimal):
            raise TypeError("risk_amount must be Decimal")
        if not self.risk_amount.is_finite() or self.risk_amount < 0:
            raise ValueError("risk_amount must be finite and non-negative")

        if not isinstance(self.position_size, int) or isinstance(self.position_size, bool):
            raise TypeError("position_size must be int")
        if self.position_size < 0:
            raise ValueError("position_size must be non-negative")

        if self.stop_loss is not None:
            if not isinstance(self.stop_loss, Decimal):
                raise TypeError("stop_loss must be Decimal or None")

            if not self.stop_loss.is_finite() or self.stop_loss <= 0:
                raise ValueError("stop_loss must be finite and greater than zero")

        if not isinstance(self.reason, str):
            raise TypeError("reason must be str")
        if not self.reason.strip():
            raise ValueError("reason cannot be empty")

        
        if self.approved:

            if self.risk_amount <= 0:
                raise ValueError("Approved assessment must have positive risk_amount")

            if self.position_size <= 0:
                raise ValueError("Approved assessment must have positive position_size")

            if self.stop_loss is None:
                raise ValueError("Approved assessment must have stop_loss")

        else:
            if self.position_size != 0:
                raise ValueError("Rejected assessment must have zero position_size")

            if self.stop_loss is not None:
                raise ValueError("Rejected assessment must not have stop_loss")


        if not self.approved and self.risk_amount != Decimal("0"):
            raise ValueError("Rejected assessment must have zero risk_amount")