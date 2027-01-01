from decimal import Decimal
from unittest.mock import patch

import pytest

from trading_lab.domain.models.portfolio import Portfolio
from trading_lab.domain.models.position import Position


@pytest.fixture
def portfolio():
    return Portfolio(
        initial_capital=Decimal("10000"),
        cash=Decimal("10000"),
        positions={},
    )


@pytest.fixture
def portfolio_with_position():
    return Portfolio(
        initial_capital=Decimal("10000"),
        cash=Decimal("5000"),
        positions={
            "gpw:CDR": Position(
                symbol="gpw:CDR",
                quantity=50,
                average_entry_price=Decimal("100"),
            )
        },
    )


# ============================================================
# __post_init__
# ============================================================

def test_portfolio_creation_successfully(portfolio):
    assert portfolio.initial_capital == Decimal("10000")
    assert portfolio.cash == Decimal("10000")
    assert portfolio.positions == {}
    assert portfolio.realized_pnl == Decimal("0")


def test_portfolio_rejects_invalid_initial_capital_type():
    with pytest.raises(TypeError):
        Portfolio(
            initial_capital=10000,
            cash=Decimal("10000"),
            positions={},
        )


@pytest.mark.parametrize(
    "initial_capital",
    [
        Decimal("0"),
        Decimal("-100"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_portfolio_rejects_invalid_initial_capital(initial_capital):
    with pytest.raises(ValueError):
        Portfolio(
            initial_capital=initial_capital,
            cash=Decimal("10000"),
            positions={},
        )


def test_portfolio_rejects_invalid_cash_type():
    with pytest.raises(TypeError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=10000,
            positions={},
        )


@pytest.mark.parametrize(
    "cash",
    [
        Decimal("-1"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_portfolio_rejects_invalid_cash(cash):
    with pytest.raises(ValueError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=cash,
            positions={},
        )


def test_portfolio_rejects_invalid_positions_type():
    with pytest.raises(TypeError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=Decimal("10000"),
            positions=[],
        )


def test_portfolio_rejects_invalid_position_symbol_type():
    with pytest.raises(TypeError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=Decimal("10000"),
            positions={
                123: Position(
                    symbol="gpw:CDR",
                    quantity=10,
                    average_entry_price=Decimal("100"),
                )
            },
        )


@pytest.mark.parametrize("symbol", ["", " ", "   "])
def test_portfolio_rejects_empty_position_symbol(symbol):
    with pytest.raises(ValueError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=Decimal("10000"),
            positions={
                symbol: Position(
                    symbol=symbol,
                    quantity=10,
                    average_entry_price=Decimal("100"),
                )
            },
        )


def test_portfolio_rejects_invalid_position_value():
    with pytest.raises(TypeError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=Decimal("10000"),
            positions={"gpw:CDR": "invalid"},
        )


def test_portfolio_rejects_mismatched_position_symbol():
    with pytest.raises(ValueError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=Decimal("10000"),
            positions={
                "gpw:CDR": Position(
                    symbol="gpw:PKN",
                    quantity=10,
                    average_entry_price=Decimal("100"),
                )
            },
        )


def test_portfolio_rejects_invalid_realized_pnl_type():
    with pytest.raises(TypeError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=Decimal("10000"),
            positions={},
            realized_pnl=100,
        )


@pytest.mark.parametrize(
    "realized_pnl",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_portfolio_rejects_non_finite_realized_pnl(realized_pnl):
    with pytest.raises(ValueError):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=Decimal("10000"),
            positions={},
            realized_pnl=realized_pnl,
        )


# ============================================================
# buy
# ============================================================

def test_buy_creates_new_position(portfolio):
    portfolio.buy(
        symbol="gpw:CDR",
        quantity=10,
        price=Decimal("100"),
    )

    assert "gpw:CDR" in portfolio.positions
    assert portfolio.positions["gpw:CDR"].quantity == 10
    assert portfolio.positions["gpw:CDR"].average_entry_price == Decimal("100")
    assert portfolio.cash == Decimal("9000")


def test_buy_updates_existing_position(portfolio_with_position):
    portfolio_with_position.cash = Decimal("10000")

    portfolio_with_position.buy(
        symbol="gpw:CDR",
        quantity=50,
        price=Decimal("120"),
    )

    position = portfolio_with_position.positions["gpw:CDR"]

    assert position.quantity == 100
    assert position.average_entry_price == Decimal("110")
    assert portfolio_with_position.cash == Decimal("4000")


def test_buy_rejects_invalid_symbol_type(portfolio):
    with pytest.raises(TypeError):
        portfolio.buy(123, 10, Decimal("100"))


@pytest.mark.parametrize("symbol", ["", " ", "   "])
def test_buy_rejects_empty_symbol(portfolio, symbol):
    with pytest.raises(ValueError):
        portfolio.buy(symbol, 10, Decimal("100"))


@pytest.mark.parametrize("quantity", [1.5, "10", True, False])
def test_buy_rejects_invalid_quantity_type(portfolio, quantity):
    with pytest.raises(TypeError):
        portfolio.buy("gpw:CDR", quantity, Decimal("100"))


def test_buy_rejects_non_positive_quantity(portfolio):
    with pytest.raises(ValueError):
        portfolio.buy("gpw:CDR", 0, Decimal("100"))


def test_buy_rejects_invalid_price_type(portfolio):
    with pytest.raises(TypeError):
        portfolio.buy("gpw:CDR", 10, 100)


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
def test_buy_rejects_invalid_price(portfolio, price):
    with pytest.raises(ValueError):
        portfolio.buy("gpw:CDR", 10, price)


def test_buy_rejects_insufficient_cash(portfolio):
    with pytest.raises(ValueError):
        portfolio.buy(
            "gpw:CDR",
            100,
            Decimal("150"),
        )

    assert portfolio.cash == Decimal("10000")
    assert portfolio.positions == {}


# ============================================================
# sell
# ============================================================

def test_sell_reduces_existing_position(portfolio_with_position):
    portfolio_with_position.sell(
        symbol="gpw:CDR",
        quantity=10,
        price=Decimal("120"),
    )

    position = portfolio_with_position.positions["gpw:CDR"]

    assert position.quantity == 40
    assert portfolio_with_position.cash == Decimal("6200")
    assert portfolio_with_position.realized_pnl == Decimal("200")


def test_sell_closes_position_completely(portfolio_with_position):
    portfolio_with_position.sell(
        symbol="gpw:CDR",
        quantity=50,
        price=Decimal("120"),
    )

    assert "gpw:CDR" not in portfolio_with_position.positions
    assert portfolio_with_position.cash == Decimal("11000")
    assert portfolio_with_position.realized_pnl == Decimal("1000")


def test_sell_records_realized_loss(portfolio_with_position):
    portfolio_with_position.sell(
        symbol="gpw:CDR",
        quantity=10,
        price=Decimal("80"),
    )

    assert portfolio_with_position.realized_pnl == Decimal("-200")


def test_sell_rejects_invalid_symbol_type(portfolio):
    with pytest.raises(TypeError):
        portfolio.sell(123, 10, Decimal("100"))


@pytest.mark.parametrize("symbol", ["", " ", "   "])
def test_sell_rejects_empty_symbol(portfolio, symbol):
    with pytest.raises(ValueError):
        portfolio.sell(symbol, 10, Decimal("100"))


@pytest.mark.parametrize("quantity", [1.5, "10", True, False])
def test_sell_rejects_invalid_quantity_type(
    portfolio_with_position, quantity
):
    with pytest.raises(TypeError):
        portfolio_with_position.sell(
            "gpw:CDR", quantity, Decimal("100")
        )


def test_sell_rejects_non_positive_quantity(portfolio_with_position):
    with pytest.raises(ValueError):
        portfolio_with_position.sell(
            "gpw:CDR", 0, Decimal("100")
        )


def test_sell_rejects_invalid_price_type(portfolio_with_position):
    with pytest.raises(TypeError):
        portfolio_with_position.sell("gpw:CDR", 10, 100)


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
def test_sell_rejects_invalid_price(portfolio_with_position, price):
    with pytest.raises(ValueError):
        portfolio_with_position.sell("gpw:CDR", 10, price)


def test_sell_rejects_missing_position(portfolio):
    with pytest.raises(ValueError):
        portfolio.sell("gpw:CDR", 10, Decimal("100"))


def test_sell_rejects_excessive_quantity(portfolio_with_position):
    with pytest.raises(ValueError):
        portfolio_with_position.sell(
            "gpw:CDR", 100, Decimal("100")
        )


# ============================================================
# _validate_market_prices / get_unrealized_pnl
# ============================================================

def test_get_unrealized_pnl_returns_profit(portfolio_with_position):
    result = portfolio_with_position.get_unrealized_pnl(
        {"gpw:CDR": Decimal("120")}
    )

    assert result == Decimal("1000")


def test_get_unrealized_pnl_returns_loss(portfolio_with_position):
    result = portfolio_with_position.get_unrealized_pnl(
        {"gpw:CDR": Decimal("80")}
    )

    assert result == Decimal("-1000")


def test_get_unrealized_pnl_returns_zero_when_no_positions(portfolio):
    result = portfolio.get_unrealized_pnl({})

    assert result == Decimal("0")


def test_get_unrealized_pnl_handles_multiple_positions():
    portfolio = Portfolio(
        initial_capital=Decimal("10000"),
        cash=Decimal("5000"),
        positions={
            "gpw:CDR": Position(
                symbol="gpw:CDR",
                quantity=10,
                average_entry_price=Decimal("100"),
            ),
            "gpw:PKN": Position(
                symbol="gpw:PKN",
                quantity=20,
                average_entry_price=Decimal("50"),
            ),
        },
    )

    result = portfolio.get_unrealized_pnl({
        "gpw:CDR": Decimal("120"),
        "gpw:PKN": Decimal("45"),
    })

    assert result == Decimal("100")


def test_get_unrealized_pnl_ignores_additional_market_prices(
    portfolio_with_position,
):
    result = portfolio_with_position.get_unrealized_pnl({
        "gpw:CDR": Decimal("120"),
        "gpw:PKN": Decimal("100"),
    })

    assert result == Decimal("1000")


def test_get_unrealized_pnl_rejects_invalid_market_prices_type(
    portfolio,
):
    with pytest.raises(TypeError):
        portfolio.get_unrealized_pnl([])


@pytest.mark.parametrize(
    "market_prices",
    [
        {123: Decimal("100")},
        {"": Decimal("100")},
        {"   ": Decimal("100")},
    ],
)
def test_get_unrealized_pnl_rejects_invalid_market_price_keys(
    portfolio, market_prices
):
    with pytest.raises((TypeError, ValueError)):
        portfolio.get_unrealized_pnl(market_prices)


def test_get_unrealized_pnl_rejects_invalid_market_price_value_type(
    portfolio,
):
    with pytest.raises(TypeError):
        portfolio.get_unrealized_pnl({"gpw:CDR": 100})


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
def test_get_unrealized_pnl_rejects_invalid_market_price(
    portfolio, price
):
    with pytest.raises(ValueError):
        portfolio.get_unrealized_pnl({"gpw:CDR": price})


def test_get_unrealized_pnl_rejects_missing_market_price(
    portfolio_with_position,
):
    with pytest.raises(ValueError):
        portfolio_with_position.get_unrealized_pnl({})


# ============================================================
# calculate_equity
# ============================================================

def test_calculate_equity_returns_cash_and_position_value(
    portfolio_with_position,
):
    result = portfolio_with_position.calculate_equity(
        {"gpw:CDR": Decimal("120")}
    )

    assert result == Decimal("11000")


def test_calculate_equity_returns_cash_when_no_positions(portfolio):
    result = portfolio.calculate_equity({})

    assert result == Decimal("10000")


def test_calculate_equity_handles_multiple_positions():
    portfolio = Portfolio(
        initial_capital=Decimal("10000"),
        cash=Decimal("5000"),
        positions={
            "gpw:CDR": Position(
                symbol="gpw:CDR",
                quantity=10,
                average_entry_price=Decimal("100"),
            ),
            "gpw:PKN": Position(
                symbol="gpw:PKN",
                quantity=20,
                average_entry_price=Decimal("50"),
            ),
        },
    )

    result = portfolio.calculate_equity({
        "gpw:CDR": Decimal("120"),
        "gpw:PKN": Decimal("45"),
    })

    assert result == Decimal("7100")


def test_calculate_equity_ignores_additional_market_prices(
    portfolio_with_position,
):
    result = portfolio_with_position.calculate_equity({
        "gpw:CDR": Decimal("120"),
        "gpw:PKN": Decimal("100"),
    })

    assert result == Decimal("11000")


def test_calculate_equity_rejects_invalid_market_prices_type(
    portfolio,
):
    with pytest.raises(TypeError):
        portfolio.calculate_equity([])


@pytest.mark.parametrize(
    "market_prices",
    [
        {123: Decimal("100")},
        {"": Decimal("100")},
        {"   ": Decimal("100")},
    ],
)
def test_calculate_equity_rejects_invalid_market_price_keys(
    portfolio, market_prices
):
    with pytest.raises((TypeError, ValueError)):
        portfolio.calculate_equity(market_prices)


def test_calculate_equity_rejects_invalid_market_price_value_type(
    portfolio,
):
    with pytest.raises(TypeError):
        portfolio.calculate_equity({"gpw:CDR": 100})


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
def test_calculate_equity_rejects_invalid_market_price(
    portfolio, price
):
    with pytest.raises(ValueError):
        portfolio.calculate_equity({"gpw:CDR": price})


def test_calculate_equity_rejects_missing_market_price(
    portfolio_with_position,
):
    with pytest.raises(ValueError):
        portfolio_with_position.calculate_equity({})


def test_portfolio_rejects_empty_dictionary_key():
    position = Position(
        symbol="gpw:CDR",
        quantity=10,
        average_entry_price=Decimal("100"),
    )

    with pytest.raises(ValueError, match="Position symbol cannot be empty"):
        Portfolio(
            initial_capital=Decimal("10000"),
            cash=Decimal("10000"),
            positions={" ": position},
        )