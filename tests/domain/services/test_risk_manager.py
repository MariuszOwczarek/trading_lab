from decimal import Decimal
from unittest.mock import Mock

import pytest

from trading_lab.domain.services.risk_manager import RiskManager
from trading_lab.domain.models.trading_signal import SignalType, TradingSignal


@pytest.fixture
def risk_manager():
    return RiskManager(
        capital=Decimal("10000"),
        risk_percentage=Decimal("1")
    )


# calculate_stop_loss

def test_calculate_stop_loss(risk_manager):
    result = risk_manager.calculate_stop_loss(
        entry_price=Decimal("100"),
        atr=Decimal("5")
    )

    assert result == Decimal("90")


@pytest.mark.parametrize(
    "entry_price, atr",
    [
        (Decimal("0"), Decimal("5")),
        (Decimal("-100"), Decimal("5")),
        (Decimal("100"), Decimal("0")),
        (Decimal("100"), Decimal("-5")),
        (Decimal("NaN"), Decimal("5")),
        (Decimal("100"), Decimal("Infinity")),
    ]
)
def test_calculate_stop_loss_rejects_invalid_values(
    risk_manager, entry_price, atr
):
    with pytest.raises(ValueError):
        risk_manager.calculate_stop_loss(entry_price, atr)


def test_calculate_stop_loss_rejects_non_decimal_values(risk_manager):
    with pytest.raises(TypeError):
        risk_manager.calculate_stop_loss(
            entry_price=100,
            atr=Decimal("5")
        )


def test_calculate_stop_loss_rejects_stop_loss_below_zero(risk_manager):
    with pytest.raises(ValueError):
        risk_manager.calculate_stop_loss(
            entry_price=Decimal("5"),
            atr=Decimal("10")
        )


# calculate_position_size

def test_calculate_position_size(risk_manager):
    result = risk_manager.calculate_position_size(
        entry_price=Decimal("100"),
        stop_loss=Decimal("90")
    )

    assert result == 10


def test_calculate_position_size_respects_available_capital(risk_manager):
    result = risk_manager.calculate_position_size(
        entry_price=Decimal("5000"),
        stop_loss=Decimal("4950")
    )

    assert result == 2


def test_calculate_position_size_rounds_down(risk_manager):
    result = risk_manager.calculate_position_size(
        entry_price=Decimal("300"),
        stop_loss=Decimal("250")
    )

    assert result == 2


def test_calculate_position_size_requires_entry_above_stop_loss(risk_manager):
    with pytest.raises(ValueError):
        risk_manager.calculate_position_size(
            entry_price=Decimal("90"),
            stop_loss=Decimal("100")
        )


def test_calculate_position_size_rejects_equal_prices(risk_manager):
    with pytest.raises(ValueError):
        risk_manager.calculate_position_size(
            entry_price=Decimal("100"),
            stop_loss=Decimal("100")
        )


# calculate_risk_amount

def test_calculate_risk_amount(risk_manager):
    result = risk_manager.calculate_risk_amount()

    assert result == Decimal("100")


# assess_risk

def test_assess_risk_approves_buy_signal(risk_manager):
    signal = Mock()
    signal.signal_type = SignalType.BUY
    signal.price = Decimal("100")

    result = risk_manager.assess_risk(
        signal=signal,
        atr=Decimal("5")
    )

    assert result.approved is True
    assert result.position_size == 10
    assert result.stop_loss == Decimal("90")
    assert result.risk_amount == Decimal("100")


@pytest.mark.parametrize(
    "signal_type",
    [SignalType.SELL, SignalType.NO_TRADE]
)
def test_assess_risk_rejects_non_buy_signal(risk_manager, signal_type):
    signal = Mock()
    signal.signal_type = signal_type
    signal.price = Decimal("100")

    result = risk_manager.assess_risk(
        signal=signal,
        atr=Decimal("5")
    )

    assert result.approved is False
    assert result.position_size == 0
    assert result.stop_loss is None
    assert result.risk_amount == Decimal("0")



def test_assess_risk_rejects_excessive_position_size(risk_manager):
    signal = Mock()
    signal.signal_type = SignalType.BUY
    signal.price = Decimal("10000")

    result = risk_manager.assess_risk(
        signal=signal,
        atr=Decimal("4000")
    )

    assert result.approved is False
    assert result.position_size == 0
    assert result.stop_loss is None
    assert result.risk_amount == Decimal("0")


@pytest.mark.parametrize("capital", [10000, "10000", 10000.0])
def test_constructor_rejects_non_decimal_capital(capital):
    with pytest.raises(TypeError):
        RiskManager(capital, Decimal("1"))


@pytest.mark.parametrize(
    "capital",
    [
        Decimal("0"),
        Decimal("-100"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ]
)


def test_constructor_rejects_invalid_capital(capital):
    with pytest.raises(ValueError):
        RiskManager(capital, Decimal("1"))


@pytest.mark.parametrize("risk_percentage", [1, "1", 1.0])
def test_constructor_rejects_non_decimal_risk_percentage(risk_percentage):
    with pytest.raises(TypeError):
        RiskManager(Decimal("10000"), risk_percentage)



@pytest.mark.parametrize(
    "risk_percentage",
    [
        Decimal("0"),
        Decimal("-1"),
        Decimal("100.01"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ]
)
def test_constructor_rejects_invalid_risk_percentage(risk_percentage):
    with pytest.raises(ValueError):
        RiskManager(Decimal("10000"), risk_percentage)



def test_calculate_stop_loss_rejects_non_decimal_atr(risk_manager):
    with pytest.raises(TypeError):
        risk_manager.calculate_stop_loss(
            entry_price=Decimal("100"),
            atr=5
        )


def test_calculate_stop_loss_rejects_non_decimal_multiplier(risk_manager):
    with pytest.raises(TypeError):
        risk_manager.calculate_stop_loss(
            entry_price=Decimal("100"),
            atr=Decimal("5"),
            atr_multiplier=2
        )


@pytest.mark.parametrize(
    "multiplier",
    [
        Decimal("0"),
        Decimal("-1"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ]
)
def test_calculate_stop_loss_rejects_invalid_multiplier(
    risk_manager, multiplier
):
    with pytest.raises(ValueError):
        risk_manager.calculate_stop_loss(
            entry_price=Decimal("100"),
            atr=Decimal("5"),
            atr_multiplier=multiplier
        )


def test_calculate_position_size_rejects_non_decimal_entry_price(risk_manager):
    with pytest.raises(TypeError):
        risk_manager.calculate_position_size(
            entry_price=100,
            stop_loss=Decimal("90")
        )


def test_calculate_position_size_rejects_non_decimal_stop_loss(risk_manager):
    with pytest.raises(TypeError):
        risk_manager.calculate_position_size(
            entry_price=Decimal("100"),
            stop_loss=90
        )


@pytest.mark.parametrize(
    "entry_price",
    [
        Decimal("0"),
        Decimal("-100"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ]
)
def test_calculate_position_size_rejects_invalid_entry_price(
    risk_manager, entry_price
):
    with pytest.raises(ValueError):
        risk_manager.calculate_position_size(
            entry_price=entry_price,
            stop_loss=Decimal("90")
        )


@pytest.mark.parametrize(
    "stop_loss",
    [
        Decimal("0"),
        Decimal("-90"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ]
)
def test_calculate_position_size_rejects_invalid_stop_loss(
    risk_manager, stop_loss
):
    with pytest.raises(ValueError):
        risk_manager.calculate_position_size(
            entry_price=Decimal("100"),
            stop_loss=stop_loss
        )