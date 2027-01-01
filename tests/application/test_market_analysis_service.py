from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock, call
import pytest


from trading_lab.application.market_analysis_service import (
    MarketAnalysisService,
)
from trading_lab.config.settings import RISK_PERCENTAGE


def test_assess_risk_uses_dynamic_equity_and_factory():
    # Arrange
    connection = Mock()
    risk_manager = Mock()
    risk_manager_factory = Mock(return_value=risk_manager)

    portfolio = Mock()
    portfolio.calculate_equity.return_value = Decimal("12500")

    signal = SimpleNamespace(
        symbol="gpw:CDR"
    )

    market_snapshot = SimpleNamespace(
        close=Decimal("150.50"),
        atr=Decimal("4.25")
    )

    expected_assessment = Mock()
    risk_manager.assess_risk.return_value = expected_assessment

    service = MarketAnalysisService(
        connection=connection,
        risk_manager_factory=risk_manager_factory
    )

    # Act
    result = service.assess_risk(
        signal=signal,
        market_snapshot=market_snapshot,
        portfolio=portfolio
    )

    # Assert
    portfolio.calculate_equity.assert_called_once_with({
        "gpw:CDR": Decimal("150.50")
    })

    risk_manager_factory.assert_called_once_with(
        capital=Decimal("12500"),
        risk_percentage=RISK_PERCENTAGE
    )

    risk_manager.assess_risk.assert_called_once_with(
        signal=signal,
        atr=Decimal("4.25")
    )

    assert result is expected_assessment


def test_assess_risk_uses_updated_equity_on_each_call():
    connection = Mock()
    risk_manager_factory = Mock()

    first_manager = Mock()
    second_manager = Mock()

    first_manager.assess_risk.return_value = Mock()
    second_manager.assess_risk.return_value = Mock()

    risk_manager_factory.side_effect = [
        first_manager,
        second_manager
    ]

    portfolio = Mock()
    portfolio.calculate_equity.side_effect = [
        Decimal("10000"),
        Decimal("10500")
    ]

    signal = SimpleNamespace(symbol="gpw:CDR")
    market_snapshot = SimpleNamespace(
        close=Decimal("150"),
        atr=Decimal("5")
    )

    service = MarketAnalysisService(
        connection=connection,
        risk_manager_factory=risk_manager_factory
    )

    service.assess_risk(signal, market_snapshot, portfolio)
    service.assess_risk(signal, market_snapshot, portfolio)

    assert risk_manager_factory.call_args_list == [
        call(
            capital=Decimal("10000"),
            risk_percentage=RISK_PERCENTAGE
        ),
        call(
            capital=Decimal("10500"),
            risk_percentage=RISK_PERCENTAGE
        )
    ]


def test_assess_risk_propagates_equity_calculation_error():
    connection = Mock()
    risk_manager_factory = Mock()

    portfolio = Mock()
    portfolio.calculate_equity.side_effect = ValueError(
        "Unable to calculate equity"
    )

    signal = SimpleNamespace(symbol="gpw:CDR")
    market_snapshot = SimpleNamespace(
        close=Decimal("150"),
        atr=Decimal("5")
    )

    service = MarketAnalysisService(
        connection=connection,
        risk_manager_factory=risk_manager_factory
    )

    with pytest.raises(ValueError, match="Unable to calculate equity"):
        service.assess_risk(signal, market_snapshot, portfolio)

    risk_manager_factory.assert_not_called()


def test_assess_risk_propagates_factory_error():
    connection = Mock()

    risk_manager_factory = Mock(
        side_effect=ValueError("Invalid capital")
    )

    portfolio = Mock()
    portfolio.calculate_equity.return_value = Decimal("10000")

    signal = SimpleNamespace(symbol="gpw:CDR")
    market_snapshot = SimpleNamespace(
        close=Decimal("150"),
        atr=Decimal("5")
    )

    service = MarketAnalysisService(
        connection=connection,
        risk_manager_factory=risk_manager_factory
    )

    with pytest.raises(ValueError, match="Invalid capital"):
        service.assess_risk(signal, market_snapshot, portfolio)

    portfolio.calculate_equity.assert_called_once()
    risk_manager_factory.assert_called_once()


def test_assess_risk_propagates_risk_manager_error():
    connection = Mock()

    risk_manager = Mock()
    risk_manager.assess_risk.side_effect = ValueError(
        "Risk assessment failed"
    )

    risk_manager_factory = Mock(return_value=risk_manager)

    portfolio = Mock()
    portfolio.calculate_equity.return_value = Decimal("10000")

    signal = SimpleNamespace(symbol="gpw:CDR")
    market_snapshot = SimpleNamespace(
        close=Decimal("150"),
        atr=Decimal("5")
    )

    service = MarketAnalysisService(
        connection=connection,
        risk_manager_factory=risk_manager_factory
    )

    with pytest.raises(ValueError, match="Risk assessment failed"):
        service.assess_risk(signal, market_snapshot, portfolio)

    risk_manager.assess_risk.assert_called_once_with(
        signal=signal,
        atr=Decimal("5")
    )