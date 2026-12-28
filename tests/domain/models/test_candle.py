from datetime import datetime
from zoneinfo import ZoneInfo
from trading_lab.domain.models.candle import Candle
from decimal import Decimal
import pytest
from dataclasses import FrozenInstanceError

def test_candle_creation_with_valid_data():

    candle = Candle(
        "CDR",
        datetime.now(ZoneInfo("Europe/Warsaw")),
        Decimal("10.14"),
        Decimal("15.12"),
        Decimal("9.80"),
        Decimal("12.20"),
        1345
    )

    assert candle.symbol == "CDR"
    assert candle.timestamp.tzinfo is not None
    assert candle.timestamp.tzinfo == ZoneInfo("Europe/Warsaw")
    assert candle.open == Decimal("10.14")
    assert candle.high == Decimal("15.12")
    assert candle.low == Decimal("9.80")
    assert candle.close == Decimal("12.20")
    assert candle.volume == 1345


def test_candle_rejects_negative_volume():
    with pytest.raises(ValueError, match="Volume must be >= 0"):
        candle = Candle(
                "CDR",
                datetime.now(ZoneInfo("Europe/Warsaw")),
                Decimal("10.14"),
                Decimal("15.12"),
                Decimal("9.80"),
                Decimal("12.20"),
                -100
            )

def test_candle_rejects_invalid_high():
    with pytest.raises(ValueError, match="High cannot be lt Open / Close "):
        candle = Candle(
                "CDR",
                datetime.now(ZoneInfo("Europe/Warsaw")),
                Decimal("10.00"),
                Decimal("9.00"),
                Decimal("8.00"),
                Decimal("9.50"),
                1345
            )

def test_candle_rejects_invalid_low():
    with pytest.raises(ValueError, match="Low cannot be greater than Open / Close"):
        candle = Candle(
                "CDR",
                datetime.now(ZoneInfo("Europe/Warsaw")),
                Decimal("10.00"),
                Decimal("15.00"),
                Decimal("11.00"),
                Decimal("12.00"),
                1345
            )

def test_candle_rejects_naN_price():
    with pytest.raises(ValueError, match="Invalid open price"):
        candle = Candle(
            "CDR",
            datetime.now(ZoneInfo("Europe/Warsaw")),
            Decimal("NaN"),
            Decimal("15.00"),
            Decimal("11.00"),
            Decimal("12.00"),
            1345
        )

@pytest.mark.parametrize(
    "price",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
        Decimal("-10.00"),
    ]
)
def test_candle_rejects_invalid_price(price):
    with pytest.raises(ValueError, match="Invalid open price"):
        candle = Candle(
            "CDR",
            datetime.now(ZoneInfo("Europe/Warsaw")),
            price,
            Decimal("15.00"),
            Decimal("11.00"),
            Decimal("12.00"),
            1345
        )


@pytest.mark.parametrize(
    "price",
    [
        "10.50",
        10.50,
        None,
    ]
)
def test_candle_rejects_invalid_price_type(price):
    with pytest.raises(TypeError, match="Prices must be Decimal"):
        candle = Candle(
            "CDR",
            datetime.now(ZoneInfo("Europe/Warsaw")),
            price,
            Decimal("15.00"),
            Decimal("11.00"),
            Decimal("12.00"),
            1345
        )



def test_candle_rejects_naive_datetime():
    with pytest.raises(ValueError, match="Timestamp must be timezone-aware"):
        candle = Candle(
            "CDR",
            datetime(2026, 12, 25, 10, 0),
            Decimal("9.00"),
            Decimal("15.00"),
            Decimal("11.00"),
            Decimal("12.00"),
            1345
        )


@pytest.mark.parametrize(
        "symbol, expected_exception",
        [
            ("", ValueError),
            ("    ", ValueError),
            (None, TypeError)
        ]

)
def test_candle_rejects_empty_symbol(symbol, expected_exception):
    with pytest.raises(expected_exception):
        candle = Candle(
            symbol,
            datetime.now(ZoneInfo("Europe/Warsaw")),
            Decimal("9.00"),
            Decimal("15.00"),
            Decimal("11.00"),
            Decimal("12.00"),
            1345
        )

def test_frozen_instance():
    candle = Candle(
            "CDR",
            datetime.now(ZoneInfo("Europe/Warsaw")),
            Decimal("10.14"),
            Decimal("15.12"),
            Decimal("9.80"),
            Decimal("12.20"),
            1345
            )
    with pytest.raises(FrozenInstanceError):
        candle.symbol = "XRP"
