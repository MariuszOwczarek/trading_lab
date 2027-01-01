from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock
from datetime import timedelta



import pytest

from trading_lab.domain.models.order import (
    Order,
    OrderSide,
    OrderStatus,
)
from trading_lab.domain.models.risk_assessment import RiskAssessment
from trading_lab.domain.models.trading_signal import SignalType
from trading_lab.application.order_service import OrderService


@pytest.fixture
def service():
    service = OrderService(
        connection=Mock(),
        order_repository=Mock(),
        execution_repository=Mock(),
        portfolio_repository=Mock(),
        position_repository=Mock(),
        candle_repository=Mock(),
    )

    service.execution_engine = Mock()
    return service

@pytest.fixture
def portfolio():
    return SimpleNamespace(
        positions={
            "gpw:CDR": SimpleNamespace(quantity=10)
        }
    )


@pytest.fixture
def buy_order():
    return Order(
        order_id=1,
        symbol="gpw:CDR",
        side=OrderSide.BUY,
        quantity=10,
        created_at=datetime.now(timezone.utc),
    )


@pytest.fixture
def sell_order():
    return Order(
        order_id=2,
        symbol="gpw:CDR",
        side=OrderSide.SELL,
        quantity=10,
        created_at=datetime.now(timezone.utc),
    )


@pytest.fixture
def approved_risk():
    return RiskAssessment(
        approved=True,
        risk_amount=Decimal("100"),
        position_size=10,
        stop_loss=Decimal("140"),
        reason="Approved",
    )


@pytest.fixture
def rejected_risk():
    return RiskAssessment(
        approved=False,
        risk_amount=Decimal("0"),
        position_size=0,
        stop_loss=None,
        reason="Risk rejected",
    )


def test_buy_order_approved(
    service, buy_order, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    result = service.validate_order(
        buy_order, signal, approved_risk, portfolio
    )

    assert result == (True, "BUY order approved")


def test_buy_order_invalidated_by_sell_signal(
    service, buy_order, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.SELL
    )   

    result = service.validate_order(
        buy_order, signal, approved_risk, portfolio
    )

    assert result == (
        False,
        "BUY order invalidated by SELL signal"
    )


def test_buy_order_waits_for_buy_signal(
    service, buy_order, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.NO_TRADE
    )

    result = service.validate_order(
        buy_order, signal, approved_risk, portfolio
    )

    assert result == (
        None,
        "BUY order waiting for BUY signal"
    )


def test_buy_order_cancelled_when_risk_not_approved(
    service, buy_order, rejected_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    result = service.validate_order(
        buy_order,
        signal,
        rejected_risk,
        portfolio
    )

    assert result == (False, "Risk assessment not approved")


def test_sell_order_approved(
    service, sell_order, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.SELL
    )   

    result = service.validate_order(
        sell_order, signal, approved_risk, portfolio
    )

    assert result == (True, "SELL order approved")


def test_sell_order_rejected_when_position_missing(
    service, sell_order, approved_risk
):
    portfolio = SimpleNamespace(positions={})
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.SELL
    )

    result = service.validate_order(
        sell_order, signal, approved_risk, portfolio
    )

    assert result == (
        False,
        "Position no longer exists"
    )


def test_sell_order_waits_for_sell_signal(
    service, sell_order, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    result = service.validate_order(
        sell_order, signal, approved_risk, portfolio
    )

    assert result == (
        None,
        "SELL order waiting for SELL signal"
    )



def test_buy_order_rejected_when_quantity_exceeds_risk_position_size(
    service, buy_order, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    # Order quantity = 10, aktualny limit ryzyka = 5
    risk_assessment = RiskAssessment(
        approved=True,
        risk_amount=Decimal("50"),
        position_size=5,
        stop_loss=Decimal("140"),
        reason="Approved",
    )

    result = service.validate_order(
        buy_order, signal, risk_assessment, portfolio
    )

    assert result == (
        False,
        "Order quantity exceeds approved position size"
    )



def test_generate_order_creates_buy_order(
    service, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    service.order_repository.get_pending_orders.return_value = []
    service.connection.execute.return_value.fetchone.return_value = (3,)

    result = service.generate_order(
        signal=signal,
        risk_assessment=approved_risk,
        portfolio=portfolio
    )

    assert isinstance(result, Order)
    assert result.order_id == 3
    assert result.symbol == "gpw:CDR"
    assert result.side == OrderSide.BUY
    assert result.quantity == 10
    assert result.status == OrderStatus.PENDING

    service.order_repository.save_order.assert_called_once_with(result)
    service.connection.commit.assert_called_once()

def test_generate_order_does_not_create_buy_order_when_risk_rejected(
    service, rejected_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    service.order_repository.get_pending_orders.return_value = []

    result = service.generate_order(
        signal=signal,
        risk_assessment=rejected_risk,
        portfolio=portfolio
    )

    assert result is None

    service.connection.execute.assert_not_called()
    service.order_repository.save_order.assert_not_called()
    service.connection.commit.assert_not_called()


def test_generate_order_creates_sell_order(
    service, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.SELL
    )

    service.order_repository.get_pending_orders.return_value = []
    service.connection.execute.return_value.fetchone.return_value = (4,)

    result = service.generate_order(
        signal=signal,
        risk_assessment=approved_risk,
        portfolio=portfolio
    )

    assert isinstance(result, Order)
    assert result.order_id == 4
    assert result.symbol == "gpw:CDR"
    assert result.side == OrderSide.SELL
    assert result.quantity == 10
    assert result.status == OrderStatus.PENDING

    service.order_repository.save_order.assert_called_once_with(result)
    service.connection.commit.assert_called_once()

def test_generate_order_returns_none_when_pending_order_exists(
    service, approved_risk, portfolio, buy_order
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    service.order_repository.get_pending_orders.return_value = [
        buy_order
    ]

    result = service.generate_order(
        signal=signal,
        risk_assessment=approved_risk,
        portfolio=portfolio
    )

    assert result is None

    service.connection.execute.assert_not_called()
    service.order_repository.save_order.assert_not_called()
    service.connection.commit.assert_not_called()



def test_generate_order_rolls_back_when_save_fails(
    service, approved_risk, portfolio
):
    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    service.order_repository.get_pending_orders.return_value = []
    service.connection.execute.return_value.fetchone.return_value = (5,)

    service.order_repository.save_order.side_effect = RuntimeError(
        "Database error"
    )

    with pytest.raises(RuntimeError, match="Database error"):
        service.generate_order(
            signal=signal,
            risk_assessment=approved_risk,
            portfolio=portfolio
        )

    service.connection.rollback.assert_called_once()
    service.connection.commit.assert_not_called()


def test_update_order_status_commits_changes(service):
    service.update_order_status(
        order_id=1,
        status=OrderStatus.FILLED
    )

    service.order_repository.update_status.assert_called_once_with(
        1, OrderStatus.FILLED
    )
    service.connection.commit.assert_called_once()
    service.connection.rollback.assert_not_called()


def test_update_order_status_rolls_back_when_update_fails(service):
    service.order_repository.update_status.side_effect = RuntimeError(
        "Database error"
    )

    with pytest.raises(RuntimeError, match="Database error"):
        service.update_order_status(
            order_id=1,
            status=OrderStatus.FILLED
        )

    service.connection.rollback.assert_called_once()
    service.connection.commit.assert_not_called()


def test_process_pending_orders_returns_empty_list_when_no_pending_orders(service):
    service.order_repository.get_pending_orders.return_value = []

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(
            symbol="gpw:CDR",
            signal_type=SignalType.BUY
        ),
        risk_assessment=RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=Decimal("140"),
            reason="Approved"
        ),
        portfolio=SimpleNamespace(positions={})
    )

    assert results == []
    service.candle_repository.get_next_candle.assert_not_called()


def test_process_pending_orders_cancels_expired_order(service, buy_order):
    service.order_repository.get_pending_orders.return_value = [buy_order]

    candles = [
        SimpleNamespace(timestamp=buy_order.created_at + timedelta(days=i))
        for i in range(1, 6)
    ]

    results = service.process_pending_orders(
        candles=candles,
        instrument_id=1,
        signal=SimpleNamespace(
            symbol="gpw:CDR",
            signal_type=SignalType.BUY
        ),
        risk_assessment=RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=Decimal("140"),
            reason="Approved"
        ),
        portfolio=SimpleNamespace(positions={})
    )

    assert results == [{
        "order_id": buy_order.order_id,
        "status": "CANCELLED",
        "reason": "Expired"
    }]

    service.order_repository.update_status.assert_called_once_with(
        buy_order.order_id,
        OrderStatus.CANCELLED
    )
    service.candle_repository.get_next_candle.assert_not_called()


def test_process_pending_orders_cancels_expired_order(service, buy_order, approved_risk):
    service.order_repository.get_pending_orders.return_value = [buy_order]

    candles = [
        SimpleNamespace(timestamp=buy_order.created_at + timedelta(days=i))
        for i in range(1, 6)
    ]

    results = service.process_pending_orders(
        candles=candles,
        instrument_id=1,
        signal=SimpleNamespace(symbol="gpw:CDR", signal_type=SignalType.BUY),
        risk_assessment=approved_risk,
        portfolio=SimpleNamespace(positions={})
    )

    assert results[0]["status"] == "CANCELLED"
    assert results[0]["reason"] == "Expired"
    service.order_repository.update_status.assert_called_once_with(
        buy_order.order_id, OrderStatus.CANCELLED
    )
    service.candle_repository.get_next_candle.assert_not_called()


def test_process_pending_orders_cancels_invalid_buy_order(
    service, buy_order, approved_risk
):
    service.order_repository.get_pending_orders.return_value = [buy_order]

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(symbol="gpw:CDR", signal_type=SignalType.SELL),
        risk_assessment=approved_risk,
        portfolio=SimpleNamespace(positions={})
    )

    assert results[0]["status"] == "CANCELLED"
    assert results[0]["reason"] == "BUY order invalidated by SELL signal"
    service.candle_repository.get_next_candle.assert_not_called()


def test_process_pending_orders_keeps_buy_order_pending(
    service, buy_order, approved_risk
):
    service.order_repository.get_pending_orders.return_value = [buy_order]

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(symbol="gpw:CDR", signal_type=SignalType.HOLD),
        risk_assessment=approved_risk,
        portfolio=SimpleNamespace(positions={})
    )

    assert results[0]["status"] == "PENDING"
    assert results[0]["reason"] == "BUY order waiting for BUY signal"
    service.candle_repository.get_next_candle.assert_not_called()


def test_process_pending_orders_cancels_when_risk_not_approved(
    service, buy_order, rejected_risk
):
    service.order_repository.get_pending_orders.return_value = [buy_order]

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(symbol="gpw:CDR", signal_type=SignalType.BUY),
        risk_assessment=rejected_risk,
        portfolio=SimpleNamespace(positions={})
    )

    assert results[0]["status"] == "CANCELLED"
    assert results[0]["reason"] == "Risk assessment not approved"

    service.order_repository.update_status.assert_called_once_with(
        buy_order.order_id,
        OrderStatus.CANCELLED
    )

    service.candle_repository.get_next_candle.assert_not_called()


def test_process_pending_orders_waits_for_next_candle(
    service, buy_order, approved_risk
):
    service.order_repository.get_pending_orders.return_value = [buy_order]
    service.candle_repository.get_next_candle.return_value = None

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(symbol="gpw:CDR", signal_type=SignalType.BUY),
        risk_assessment=approved_risk,
        portfolio=SimpleNamespace(positions={})
    )

    assert results[0]["status"] == "PENDING"
    assert results[0]["reason"] == "Waiting for next candle"
    service.execution_engine.execute.assert_not_called()


def test_process_pending_orders_rejects_failed_execution(
    service, buy_order, approved_risk
):
    service.order_repository.get_pending_orders.return_value = [buy_order]
    service.candle_repository.get_next_candle.return_value = SimpleNamespace(
        open=Decimal("150")
    )
    service.execution_engine.execute.return_value = None

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(symbol="gpw:CDR", signal_type=SignalType.BUY),
        risk_assessment=approved_risk,
        portfolio=SimpleNamespace(positions={})
    )

    assert results[0]["status"] == "REJECTED"
    assert results[0]["reason"] == "Execution failed"
    service.order_repository.update_status.assert_called_once_with(
        buy_order.order_id, OrderStatus.REJECTED
    )


def test_process_pending_orders_fills_order(
    service, buy_order, approved_risk
):
    portfolio = SimpleNamespace(
        cash=Decimal("10000"),
        positions={},
        realized_pnl=Decimal("0")
    )

    execution = SimpleNamespace(execution_id=1)

    service.order_repository.get_pending_orders.return_value = [buy_order]
    service.candle_repository.get_next_candle.return_value = SimpleNamespace(
        open=Decimal("150")
    )
    service.execution_engine.execute.return_value = execution

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(symbol="gpw:CDR", signal_type=SignalType.BUY),
        risk_assessment=approved_risk,
        portfolio=portfolio
    )

    assert results[0]["status"] == "FILLED"
    assert results[0]["execution"] == execution

    service.execution_repository.save_execution.assert_called_once_with(execution)
    service.order_repository.update_status.assert_called_once_with(
        buy_order.order_id, OrderStatus.FILLED
    )
    service.portfolio_repository.save_portfolio.assert_called_once()
    service.position_repository.save_positions.assert_called_once()
    service.connection.commit.assert_called_once()
    service.connection.rollback.assert_not_called()


def test_process_pending_orders_rolls_back_when_execution_save_fails(
    service, buy_order, approved_risk
):
    portfolio = SimpleNamespace(
        cash=Decimal("10000"),
        positions={},
        realized_pnl=Decimal("0")
    )

    execution = SimpleNamespace(execution_id=1)

    service.order_repository.get_pending_orders.return_value = [buy_order]
    service.candle_repository.get_next_candle.return_value = SimpleNamespace(
        open=Decimal("150")
    )
    service.execution_engine.execute.return_value = execution
    service.execution_repository.save_execution.side_effect = RuntimeError(
        "Database error"
    )

    with pytest.raises(RuntimeError, match="Database error"):
        service.process_pending_orders(
            candles=[],
            instrument_id=1,
            signal=SimpleNamespace(symbol="gpw:CDR", signal_type=SignalType.BUY),
            risk_assessment=approved_risk,
            portfolio=portfolio
        )

    service.connection.rollback.assert_called_once()
    service.connection.commit.assert_not_called()


def test_process_pending_orders_fills_sell_order(
    service, sell_order, approved_risk
):
    portfolio = SimpleNamespace(
        cash=Decimal("1000"),
        positions={"gpw:CDR": SimpleNamespace(quantity=10)},
        realized_pnl=Decimal("0")
    )

    execution = SimpleNamespace(execution_id=2)

    service.order_repository.get_pending_orders.return_value = [sell_order]
    service.candle_repository.get_next_candle.return_value = SimpleNamespace(
        open=Decimal("160")
    )
    service.execution_engine.execute.return_value = execution

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(
            symbol="gpw:CDR",
            signal_type=SignalType.SELL
        ),
        risk_assessment=approved_risk,
        portfolio=portfolio
    )

    assert results[0]["status"] == "FILLED"
    assert results[0]["execution"] == execution

    service.execution_repository.save_execution.assert_called_once_with(execution)
    service.order_repository.update_status.assert_called_once_with(
        sell_order.order_id, OrderStatus.FILLED
    )
    service.portfolio_repository.save_portfolio.assert_called_once()
    service.position_repository.save_positions.assert_called_once()
    service.connection.commit.assert_called_once()


def test_process_pending_orders_rolls_back_when_portfolio_save_fails(
    service, buy_order, approved_risk
):
    portfolio = SimpleNamespace(
        cash=Decimal("10000"),
        positions={},
        realized_pnl=Decimal("0")
    )

    execution = SimpleNamespace(execution_id=3)

    service.order_repository.get_pending_orders.return_value = [buy_order]
    service.candle_repository.get_next_candle.return_value = SimpleNamespace(
        open=Decimal("150")
    )
    service.execution_engine.execute.return_value = execution

    service.portfolio_repository.save_portfolio.side_effect = RuntimeError(
        "Portfolio save failed"
    )

    with pytest.raises(RuntimeError, match="Portfolio save failed"):
        service.process_pending_orders(
            candles=[],
            instrument_id=1,
            signal=SimpleNamespace(
                symbol="gpw:CDR",
                signal_type=SignalType.BUY
            ),
            risk_assessment=approved_risk,
            portfolio=portfolio
        )

    service.execution_repository.save_execution.assert_called_once_with(execution)
    service.order_repository.update_status.assert_called_once_with(
        buy_order.order_id, OrderStatus.FILLED
    )
    service.connection.rollback.assert_called_once()
    service.connection.commit.assert_not_called()

def test_process_pending_orders_rolls_back_when_positions_save_fails(
    service, buy_order, approved_risk
):
    portfolio = SimpleNamespace(
        cash=Decimal("10000"),
        positions={},
        realized_pnl=Decimal("0")
    )

    execution = SimpleNamespace(execution_id=4)

    service.order_repository.get_pending_orders.return_value = [buy_order]
    service.candle_repository.get_next_candle.return_value = SimpleNamespace(
        open=Decimal("150")
    )
    service.execution_engine.execute.return_value = execution

    service.position_repository.save_positions.side_effect = RuntimeError(
        "Positions save failed"
    )

    with pytest.raises(RuntimeError, match="Positions save failed"):
        service.process_pending_orders(
            candles=[],
            instrument_id=1,
            signal=SimpleNamespace(
                symbol="gpw:CDR",
                signal_type=SignalType.BUY
            ),
            risk_assessment=approved_risk,
            portfolio=portfolio
        )

    service.connection.rollback.assert_called_once()
    service.connection.commit.assert_not_called()


def test_validate_order_rejects_unsupported_order_side(
    service, approved_risk, portfolio
):
    order = SimpleNamespace(
        symbol="gpw:CDR",
        side="INVALID",
        quantity=10
    )

    signal = SimpleNamespace(
        symbol="gpw:CDR",
        signal_type=SignalType.BUY
    )

    result = service.validate_order(
        order=order,
        signal=signal,
        risk_assessment=approved_risk,
        portfolio=portfolio
    )

    assert result == (False, "Unsupported order side")


def test_process_pending_orders_skips_orders_for_other_symbols(
    service, buy_order, approved_risk
):
    buy_order.symbol = "gpw:PKN"
    service.order_repository.get_pending_orders.return_value = [buy_order]

    results = service.process_pending_orders(
        candles=[],
        instrument_id=1,
        signal=SimpleNamespace(
            symbol="gpw:CDR",
            signal_type=SignalType.BUY
        ),
        risk_assessment=approved_risk,
        portfolio=SimpleNamespace(positions={})
    )

    assert results == []
    service.order_repository.update_status.assert_not_called()
    service.candle_repository.get_next_candle.assert_not_called()
