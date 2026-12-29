from decimal import Decimal
from trading_lab.domain.models.risk_assessment import RiskAssessment
from trading_lab.domain.models.trading_signal import TradingSignal, SignalType


class RiskManager:
    def __init__(self, capital: Decimal, risk_percentage: Decimal):
        if not isinstance(capital, Decimal):
            raise TypeError("Capital must be Decimal")

        if not capital.is_finite() or capital <= 0:
            raise ValueError("Capital must be finite and greater than zero")

        if not isinstance(risk_percentage, Decimal):
            raise TypeError("Risk percentage must be Decimal")

        if not risk_percentage.is_finite() or not (Decimal("0") < risk_percentage <= Decimal("100")):
            raise ValueError("Risk percentage must be between 0 and 100")

        self.capital = capital
        self.risk_percentage = risk_percentage



    def calculate_risk_amount(self) -> Decimal:
        risk_amount = self.capital * (self.risk_percentage / Decimal(100))
        return risk_amount


    def calculate_stop_loss(self, entry_price: Decimal, atr: Decimal, atr_multiplier: Decimal = Decimal("2")) -> Decimal:

        if not isinstance(entry_price, Decimal):
            raise TypeError("Entry price must be Decimal")

        if not entry_price.is_finite() or entry_price <= 0:
            raise ValueError("Entry price must be finite and greater than zero")

        if not isinstance(atr, Decimal):
            raise TypeError("ATR must be Decimal")

        if not atr.is_finite() or atr <= 0:
            raise ValueError("ATR must be finite and greater than zero")

        if not isinstance(atr_multiplier, Decimal):
            raise TypeError("ATR multiplier must be Decimal")

        if not atr_multiplier.is_finite() or atr_multiplier <= 0:
            raise ValueError("ATR multiplier must be finite and greater than zero")


        stop_loss = entry_price - (atr * atr_multiplier)

        if stop_loss <=0:
            raise ValueError("Stop Loss cannot be less than or equal 0")
        
        return stop_loss


    def calculate_position_size(self, entry_price: Decimal, stop_loss: Decimal) -> int:

        if not isinstance(entry_price, Decimal):
            raise TypeError("Entry price must be Decimal")

        if not isinstance(stop_loss, Decimal):
            raise TypeError("Stop loss must be Decimal")

        if not entry_price.is_finite() or entry_price <= 0:
            raise ValueError("Entry price must be finite and greater than zero")

        if not stop_loss.is_finite() or stop_loss <= 0:
            raise ValueError("Stop loss must be finite and greater than zero")

        if entry_price <= stop_loss:
            raise ValueError("Entry price must be greater than stop loss")


        risk_amount = self.calculate_risk_amount()
        risk_based_size = int(risk_amount / (entry_price - stop_loss))
        capital_based_size = int(self.capital / entry_price)
        position_size = min(risk_based_size, capital_based_size)

        return position_size


    def assess_risk(self, signal: TradingSignal, atr: Decimal) -> RiskAssessment:

        if signal.signal_type != SignalType.BUY:
            return RiskAssessment(
                approved=False,
                risk_amount=Decimal("0"),
                position_size=0,
                stop_loss=Decimal("0.01"),
                reason="Signal is not BUY"
            )

        stop_loss = self.calculate_stop_loss(
            entry_price=signal.price,
            atr=atr
        )

        position_size = self.calculate_position_size(
            entry_price=signal.price,
            stop_loss=stop_loss
        )

        risk_amount = (signal.price - stop_loss) * position_size

        if position_size <= 0:
            return RiskAssessment(
                approved=False,
                risk_amount=Decimal("0"),
                position_size=0,
                stop_loss=stop_loss,
                reason="Insufficient capital or excessive risk"
            )

        return RiskAssessment(
            approved=True,
            risk_amount=risk_amount,
            position_size=position_size,
            stop_loss=stop_loss,
            reason="Risk assessment approved"
        )