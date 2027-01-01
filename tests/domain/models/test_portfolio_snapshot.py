
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from trading_lab.domain.models.portfolio_snapshot import PortfolioSnapshot


@pytest.fixture
def valid_snapshot_data():
    return {
        "timestamp": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
        "cash": Decimal("5000"),
        "positions_value": Decimal("5000"),
        "equity": Decimal("10000"),
        "realized_pnl": Decimal("500"),
        "unrealized_pnl": Decimal("-200"),
    }


def test_portfolio_snapshot_creation(valid_snapshot_data):
    snapshot = PortfolioSnapshot(**valid_snapshot_data)

    assert snapshot.cash == Decimal("5000")
    assert snapshot.positions_value == Decimal("5000")
    assert snapshot.equity == Decimal("10000")
    assert snapshot.realized_pnl == Decimal("500")
    assert snapshot.unrealized_pnl == Decimal("-200")


def test_timestamp_rejects_invalid_type(valid_snapshot_data):
    valid_snapshot_data["timestamp"] = "2026-01-01"

    with pytest.raises(TypeError):
        PortfolioSnapshot(**valid_snapshot_data)


def test_timestamp_must_be_timezone_aware(valid_snapshot_data):
    valid_snapshot_data["timestamp"] = datetime(2026, 1, 1)

    with pytest.raises(ValueError):
        PortfolioSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "field",
    [
        "cash",
        "positions_value",
        "equity",
        "realized_pnl",
        "unrealized_pnl",
    ],
)
@pytest.mark.parametrize("value", [100, 100.0, "100", None, True])
def test_decimal_fields_reject_invalid_types(
    valid_snapshot_data, field, value
):
    valid_snapshot_data[field] = value

    with pytest.raises(TypeError):
        PortfolioSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "field",
    [
        "cash",
        "positions_value",
        "equity",
        "realized_pnl",
        "unrealized_pnl",
    ],
)
@pytest.mark.parametrize(
    "value",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_decimal_fields_reject_non_finite_values(
    valid_snapshot_data, field, value
):
    valid_snapshot_data[field] = value

    with pytest.raises(ValueError):
        PortfolioSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    "field",
    ["cash", "positions_value", "equity"],
)
def test_non_negative_fields_reject_negative_values(
    valid_snapshot_data, field
):
    valid_snapshot_data[field] = Decimal("-1")

    with pytest.raises(ValueError):
        PortfolioSnapshot(**valid_snapshot_data)


@pytest.mark.parametrize(
    ("realized_pnl", "unrealized_pnl"),
    [
        (Decimal("-500"), Decimal("0")),
        (Decimal("0"), Decimal("-500")),
        (Decimal("-500"), Decimal("-300")),
        (Decimal("500"), Decimal("-300")),
    ],
)
def test_pnl_fields_accept_negative_values(
    valid_snapshot_data, realized_pnl, unrealized_pnl
):
    valid_snapshot_data["realized_pnl"] = realized_pnl
    valid_snapshot_data["unrealized_pnl"] = unrealized_pnl

    snapshot = PortfolioSnapshot(**valid_snapshot_data)

    assert snapshot.realized_pnl == realized_pnl
    assert snapshot.unrealized_pnl == unrealized_pnl


@pytest.mark.parametrize(
    ("cash", "positions_value", "equity"),
    [
        (Decimal("5000"), Decimal("5000"), Decimal("9999")),
        (Decimal("5000"), Decimal("5000"), Decimal("10001")),
        (Decimal("1000"), Decimal("2000"), Decimal("5000")),
    ],
)
def test_equity_must_equal_cash_plus_positions_value(
    valid_snapshot_data, cash, positions_value, equity
):
    valid_snapshot_data["cash"] = cash
    valid_snapshot_data["positions_value"] = positions_value
    valid_snapshot_data["equity"] = equity

    with pytest.raises(ValueError):
        PortfolioSnapshot(**valid_snapshot_data)


def test_portfolio_snapshot_accepts_zero_values(valid_snapshot_data):
    valid_snapshot_data["cash"] = Decimal("0")
    valid_snapshot_data["positions_value"] = Decimal("0")
    valid_snapshot_data["equity"] = Decimal("0")
    valid_snapshot_data["realized_pnl"] = Decimal("0")
    valid_snapshot_data["unrealized_pnl"] = Decimal("0")

    snapshot = PortfolioSnapshot(**valid_snapshot_data)

    assert snapshot.equity == Decimal("0")


def test_portfolio_snapshot_is_immutable(valid_snapshot_data):
    snapshot = PortfolioSnapshot(**valid_snapshot_data)

    with pytest.raises(AttributeError):
        snapshot.cash = Decimal("2000")
