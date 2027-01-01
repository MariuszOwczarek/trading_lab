from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from trading_lab.domain.models.execution import Execution
from trading_lab.domain.models.order import OrderSide


@pytest.fixture
def execution():
    return Execution(
        order_id=1,
        execution_id="execution-001",
        symbol="gpw:CDR",
        side=OrderSide.BUY,
        quantity=10,
        price=Decimal("150.50"),
        executed_at=datetime(
            2026, 1, 1, 12, 0,
            tzinfo=ZoneInfo("Europe/Warsaw"),
        ),
    )


def test_execution_creation_successfully(execution):
    assert execution.order_id == 1
    assert execution.execution_id == "execution-001"
    assert execution.symbol == "gpw:CDR"
    assert execution.side == OrderSide.BUY
    assert execution.quantity == 10
    assert execution.price == Decimal("150.50")
    assert execution.executed_at.tzinfo is not None


# ORDER ID

@pytest.mark.parametrize("order_id", [1.5, "1", True, False, None])
def test_execution_rejects_invalid_order_id_type(order_id):
    with pytest.raises(TypeError):
        Execution(
            order_id=order_id,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=10,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


@pytest.mark.parametrize("order_id", [0, -1])
def test_execution_rejects_non_positive_order_id(order_id):
    with pytest.raises(ValueError):
        Execution(
            order_id=order_id,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=10,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


# EXECUTION ID

def test_execution_rejects_invalid_execution_id_type():
    with pytest.raises(TypeError):
        Execution(
            order_id=1,
            execution_id=123,
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=10,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


@pytest.mark.parametrize("execution_id", ["", " ", "   "])
def test_execution_rejects_empty_execution_id(execution_id):
    with pytest.raises(ValueError):
        Execution(
            order_id=1,
            execution_id=execution_id,
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=10,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


# SYMBOL

def test_execution_rejects_invalid_symbol_type():
    with pytest.raises(TypeError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol=123,
            side=OrderSide.BUY,
            quantity=10,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


@pytest.mark.parametrize("symbol", ["", " ", "   "])
def test_execution_rejects_empty_symbol(symbol):
    with pytest.raises(ValueError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol=symbol,
            side=OrderSide.BUY,
            quantity=10,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


# SIDE

def test_execution_rejects_invalid_side():
    with pytest.raises(TypeError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side="BUY",
            quantity=10,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


# QUANTITY

@pytest.mark.parametrize(
    "quantity",
    [1.5, "10", True, False, None],
)
def test_execution_rejects_invalid_quantity_type(quantity):
    with pytest.raises(TypeError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=quantity,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


@pytest.mark.parametrize("quantity", [0, -1])
def test_execution_rejects_non_positive_quantity(quantity):
    with pytest.raises(ValueError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=quantity,
            price=Decimal("150"),
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


# PRICE

def test_execution_rejects_invalid_price_type():
    with pytest.raises(TypeError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=10,
            price=150,
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


@pytest.mark.parametrize(
    "price",
    [
        Decimal("0"),
        Decimal("-100"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_execution_rejects_invalid_price(price):
    with pytest.raises(ValueError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=10,
            price=price,
            executed_at=datetime.now(ZoneInfo("Europe/Warsaw")),
        )


# EXECUTED AT

def test_execution_rejects_invalid_executed_at_type():
    with pytest.raises(TypeError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=10,
            price=Decimal("150"),
            executed_at="2026-01-01",
        )


def test_execution_rejects_naive_datetime():
    with pytest.raises(ValueError):
        Execution(
            order_id=1,
            execution_id="execution-001",
            symbol="gpw:CDR",
            side=OrderSide.BUY,
            quantity=10,
            price=Decimal("150"),
            executed_at=datetime(2026, 1, 1, 12, 0),
        )


# IMMUTABILITY

def test_execution_is_immutable(execution):
    with pytest.raises(AttributeError):
        execution.quantity = 20