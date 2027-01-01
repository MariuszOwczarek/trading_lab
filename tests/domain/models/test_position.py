from decimal import Decimal

import pytest

from trading_lab.domain.models.position import Position


def test_position_creation_successfully():
    position = Position(
        symbol="gpw:CDR",
        quantity=10,
        average_entry_price=Decimal("100"),
    )

    assert position.symbol == "gpw:CDR"
    assert position.quantity == 10
    assert position.average_entry_price == Decimal("100")


# SYMBOL

def test_position_rejects_invalid_symbol_type():
    with pytest.raises(TypeError):
        Position(
            symbol=123,
            quantity=10,
            average_entry_price=Decimal("100"),
        )


@pytest.mark.parametrize("symbol", ["", " ", "   "])
def test_position_rejects_empty_symbol(symbol):
    with pytest.raises(ValueError):
        Position(
            symbol=symbol,
            quantity=10,
            average_entry_price=Decimal("100"),
        )


# QUANTITY

@pytest.mark.parametrize(
    "quantity",
    [1.5, "10", True, False, None],
)
def test_position_rejects_invalid_quantity_type(quantity):
    with pytest.raises(TypeError):
        Position(
            symbol="gpw:CDR",
            quantity=quantity,
            average_entry_price=Decimal("100"),
        )


def test_position_rejects_zero_quantity():
    with pytest.raises(ValueError):
        Position(
            symbol="gpw:CDR",
            quantity=0,
            average_entry_price=Decimal("100"),
        )


def test_position_rejects_negative_quantity():
    with pytest.raises(ValueError):
        Position(
            symbol="gpw:CDR",
            quantity=-10,
            average_entry_price=Decimal("100"),
        )


# AVERAGE ENTRY PRICE

def test_position_rejects_invalid_average_entry_price_type():
    with pytest.raises(TypeError):
        Position(
            symbol="gpw:CDR",
            quantity=10,
            average_entry_price=100,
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
def test_position_rejects_invalid_average_entry_price(price):
    with pytest.raises(ValueError):
        Position(
            symbol="gpw:CDR",
            quantity=10,
            average_entry_price=price,
        )