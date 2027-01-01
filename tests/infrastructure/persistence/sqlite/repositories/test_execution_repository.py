import sqlite3
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from trading_lab.domain.models.execution import Execution
from trading_lab.domain.models.order import OrderSide
from trading_lab.infrastructure.persistence.sqlite.repositories.execution_repository import (
    ExecutionRepository,
)


@pytest.fixture
def connection():
    connection = sqlite3.connect(":memory:")

    connection.execute("""
        CREATE TABLE instruments (
            id INTEGER PRIMARY KEY,
            symbol TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            instrument_id INTEGER NOT NULL,
            side TEXT NOT NULL,
            FOREIGN KEY (instrument_id) REFERENCES instruments(id)
        )
    """)

    connection.execute("""
        CREATE TABLE executions (
            execution_id TEXT PRIMARY KEY,
            order_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price TEXT NOT NULL,
            executed_at TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    """)

    connection.execute(
        "INSERT INTO instruments (id, symbol) VALUES (?, ?)",
        (1, "gpw:CDR"),
    )

    connection.execute(
        "INSERT INTO orders (order_id, instrument_id, side) VALUES (?, ?, ?)",
        (1, 1, OrderSide.BUY.value),
    )

    connection.commit()

    yield connection

    connection.close()


@pytest.fixture
def repository(connection):
    return ExecutionRepository(connection)


@pytest.fixture
def execution():
    return Execution(
        execution_id="execution-001",
        order_id=1,
        symbol="gpw:CDR",
        side=OrderSide.BUY,
        quantity=10,
        price=Decimal("150.50"),
        executed_at=datetime(
            2026, 1, 1, 12, 0,
            tzinfo=ZoneInfo("Europe/Warsaw"),
        ),
    )


def test_save_execution(repository, execution, connection):
    repository.save_execution(execution)

    row = connection.execute(
        """
        SELECT execution_id, order_id, quantity, price, executed_at
        FROM executions
        WHERE execution_id = ?
        """,
        (execution.execution_id,),
    ).fetchone()

    assert row is not None
    assert row[0] == execution.execution_id
    assert row[1] == execution.order_id
    assert row[2] == execution.quantity
    assert Decimal(row[3]) == execution.price
    assert datetime.fromisoformat(row[4]) == execution.executed_at


def test_get_execution_by_id_returns_execution(
    repository, execution
):
    repository.save_execution(execution)

    result = repository.get_execution_by_id(
        execution.execution_id
    )

    assert result == execution


def test_get_execution_by_id_returns_none_when_not_found(
    repository,
):
    result = repository.get_execution_by_id("unknown-id")

    assert result is None


def test_get_executions_by_order_id_returns_executions(
    repository, execution
):
    repository.save_execution(execution)

    result = repository.get_executions_by_order_id(
        execution.order_id
    )

    assert len(result) == 1
    assert result[0] == execution


def test_get_executions_by_order_id_returns_empty_list(
    repository,
):
    result = repository.get_executions_by_order_id(999)

    assert result == []


def test_get_all_executions_returns_all_executions(
    repository, execution
):
    repository.save_execution(execution)

    result = repository.get_all_executions()

    assert len(result) == 1
    assert result[0] == execution


def test_get_all_executions_returns_empty_list(
    repository,
):
    result = repository.get_all_executions()

    assert result == []


def test_map_row_to_execution(repository, execution):
    row = (
        execution.execution_id,
        execution.order_id,
        execution.symbol,
        execution.side.value,
        execution.quantity,
        str(execution.price),
        execution.executed_at.isoformat(),
    )

    result = repository._map_row_to_execution(row)

    assert result == execution
    assert isinstance(result.price, Decimal)
    assert isinstance(result.executed_at, datetime)
    assert isinstance(result.side, OrderSide)


def test_get_all_executions_returns_executions_in_time_order(
    repository, execution
):
    later_execution = Execution(
        execution_id="execution-002",
        order_id=1,
        symbol="gpw:CDR",
        side=OrderSide.BUY,
        quantity=5,
        price=Decimal("155.00"),
        executed_at=datetime(
            2026, 1, 2, 12, 0,
            tzinfo=ZoneInfo("Europe/Warsaw"),
        ),
    )

    repository.save_execution(later_execution)
    repository.save_execution(execution)

    result = repository.get_all_executions()

    assert len(result) == 2
    assert result[0] == execution
    assert result[1] == later_execution