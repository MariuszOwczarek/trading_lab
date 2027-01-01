
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo
from unittest.mock import Mock

import pytest
from unittest.mock import patch

from trading_lab.domain.models.order import Order, OrderSide, OrderStatus
from trading_lab.domain.models.portfolio import Portfolio
from trading_lab.domain.models.position import Position
from trading_lab.domain.models.execution import Execution
from trading_lab.domain.services.execution_engine import ExecutionEngine


@pytest.fixture
def engine():
    return ExecutionEngine()


@pytest.fixture
def portfolio():
    return Portfolio(
        initial_capital=Decimal("10000"),
        cash=Decimal("10000"),
        positions={}
    )


@pytest.fixture
def buy_order():
    return Order(
        order_id=1,
        symbol="gpw:CDR",
        side=OrderSide.BUY,
        quantity=10,
        created_at=datetime.now(ZoneInfo("Europe/Warsaw"))
    )


@pytest.fixture
def sell_order():
    return Order(
        order_id=2,
        symbol="gpw:CDR",
        side=OrderSide.SELL,
        quantity=5,
        created_at=datetime.now(ZoneInfo("Europe/Warsaw"))
    )


@pytest.fixture
def portfolio_with_position():
    return Portfolio(
        initial_capital=Decimal("10000"),
        cash=Decimal("5000"),
        positions={
            "gpw:CDR": Position(
                symbol="gpw:CDR",
                quantity=10,
                average_entry_price=Decimal("100")
            )
        }
    )



def test_execute_rejects_invalid_execution_price_type(
    engine, buy_order, portfolio
):
    with pytest.raises(TypeError, match="Execution price must be Decimal"):
        engine.execute(buy_order, portfolio, 150.0)


@pytest.mark.parametrize(
    "price",
    [
        Decimal("0"),
        Decimal("-10"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ]
)
def test_execute_rejects_invalid_execution_price(
    engine, buy_order, portfolio, price
):
    with pytest.raises(ValueError):
        engine.execute(buy_order, portfolio, price)


def test_execute_rejects_invalid_order_type(engine, portfolio):
    with pytest.raises(TypeError, match="Order must be Order instance"):
        engine.execute("invalid", portfolio, Decimal("150"))


def test_execute_rejects_invalid_portfolio_type(engine, buy_order):
    with pytest.raises(TypeError, match="Portfolio must be Portfolio instance"):
        engine.execute(buy_order, "invalid", Decimal("150"))


@pytest.mark.parametrize(
    "status",
    [
        OrderStatus.FILLED,
        OrderStatus.CANCELLED,
        OrderStatus.REJECTED,
    ]
)
def test_execute_returns_none_when_order_is_not_pending(
    engine, buy_order, portfolio, status
):
    buy_order.status = status

    result = engine.execute(
        buy_order,
        portfolio,
        Decimal("150")
    )

    assert result is None
    assert portfolio.cash == Decimal("10000")
    assert portfolio.positions == {}


def test_execute_buy_order_successfully(
    engine, buy_order, portfolio
):
    result = engine.execute(
        buy_order,
        portfolio,
        Decimal("150")
    )

    assert isinstance(result, Execution)
    assert result.order_id == buy_order.order_id
    assert result.symbol == "gpw:CDR"
    assert result.side == OrderSide.BUY
    assert result.quantity == 10
    assert result.price == Decimal("150")

    assert portfolio.cash == Decimal("8500")
    assert portfolio.positions["gpw:CDR"].quantity == 10
    assert portfolio.positions["gpw:CDR"].average_entry_price == Decimal("150")


def test_execute_buy_returns_none_when_insufficient_cash(
    engine, buy_order
):
    portfolio = Portfolio(
        initial_capital=Decimal("1000"),
        cash=Decimal("1000"),
        positions={}
    )

    result = engine.execute(
        buy_order,
        portfolio,
        Decimal("150")
    )

    assert result is None
    assert portfolio.cash == Decimal("1000")
    assert portfolio.positions == {}


def test_execute_sell_order_successfully(
    engine, sell_order, portfolio_with_position
):
    result = engine.execute(
        sell_order,
        portfolio_with_position,
        Decimal("120")
    )

    assert isinstance(result, Execution)
    assert result.order_id == sell_order.order_id
    assert result.side == OrderSide.SELL
    assert result.quantity == 5
    assert result.price == Decimal("120")

    assert portfolio_with_position.cash == Decimal("5600")
    assert portfolio_with_position.positions["gpw:CDR"].quantity == 5
    assert portfolio_with_position.realized_pnl == Decimal("100")


def test_execute_sell_returns_none_when_position_missing(
    engine, sell_order, portfolio
):
    result = engine.execute(
        sell_order,
        portfolio,
        Decimal("120")
    )

    assert result is None
    assert portfolio.cash == Decimal("10000")
    assert portfolio.positions == {}


def test_execute_sell_returns_none_when_quantity_exceeds_position(
    engine, sell_order, portfolio_with_position
):
    sell_order.quantity = 15

    result = engine.execute(
        sell_order,
        portfolio_with_position,
        Decimal("120")
    )

    assert result is None
    assert portfolio_with_position.cash == Decimal("5000")
    assert portfolio_with_position.positions["gpw:CDR"].quantity == 10
    assert portfolio_with_position.realized_pnl == Decimal("0")


@pytest.mark.parametrize(
    "exception",
    [
        ValueError("Invalid portfolio operation"),
        TypeError("Invalid argument"),
    ]
)
def test_execute_returns_none_when_portfolio_operation_fails(
    engine, buy_order, portfolio, exception
):
    with patch.object(
        Portfolio,
        "buy",
        side_effect=exception
    ):
        result = engine.execute(
            buy_order,
            portfolio,
            Decimal("150")
        )

    assert result is None