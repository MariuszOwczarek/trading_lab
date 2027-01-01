from decimal import Decimal

import pytest

from trading_lab.domain.models.risk_assessment import RiskAssessment


def test_create_approved_assessment():
    assessment = RiskAssessment(
        approved=True,
        risk_amount=Decimal("100"),
        position_size=10,
        stop_loss=Decimal("90"),
        reason="Risk assessment approved"
    )

    assert assessment.approved is True
    assert assessment.risk_amount == Decimal("100")
    assert assessment.position_size == 10
    assert assessment.stop_loss == Decimal("90")


def test_create_rejected_assessment():
    assessment = RiskAssessment(
        approved=False,
        risk_amount=Decimal("0"),
        position_size=0,
        stop_loss=None,
        reason="Signal is not BUY"
    )

    assert assessment.approved is False
    assert assessment.risk_amount == Decimal("0")
    assert assessment.position_size == 0
    assert assessment.stop_loss is None


@pytest.mark.parametrize("value", [100, "100", 100.0])
def test_risk_amount_must_be_decimal(value):
    with pytest.raises(TypeError):
        RiskAssessment(
            approved=True,
            risk_amount=value,
            position_size=10,
            stop_loss=Decimal("90"),
            reason="Approved"
        )


@pytest.mark.parametrize(
    "value",
    [
        Decimal("-1"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ]
)
def test_risk_amount_must_be_finite_and_non_negative(value):
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=True,
            risk_amount=value,
            position_size=10,
            stop_loss=Decimal("90"),
            reason="Approved"
        )


@pytest.mark.parametrize("value", [True, 1.5, "10"])
def test_position_size_must_be_integer(value):
    with pytest.raises(TypeError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=value,
            stop_loss=Decimal("90"),
            reason="Approved"
        )


def test_position_size_cannot_be_negative():
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=-1,
            stop_loss=Decimal("90"),
            reason="Approved"
        )


def test_stop_loss_must_be_decimal_or_none():
    with pytest.raises(TypeError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=90,
            reason="Approved"
        )


@pytest.mark.parametrize(
    "value",
    [
        Decimal("0"),
        Decimal("-10"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ]
)
def test_stop_loss_must_be_positive_and_finite(value):
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=value,
            reason="Approved"
        )


@pytest.mark.parametrize("reason", ["", " ", "   "])
def test_reason_cannot_be_empty(reason):
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=Decimal("90"),
            reason=reason
        )


def test_approved_assessment_requires_positive_position_size():
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=0,
            stop_loss=Decimal("90"),
            reason="Approved"
        )


def test_approved_assessment_requires_stop_loss():
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=None,
            reason="Approved"
        )


def test_rejected_assessment_requires_zero_position_size():
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=False,
            risk_amount=Decimal("0"),
            position_size=10,
            stop_loss=None,
            reason="Rejected"
        )


def test_rejected_assessment_requires_none_stop_loss():
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=False,
            risk_amount=Decimal("0"),
            position_size=0,
            stop_loss=Decimal("90"),
            reason="Rejected"
        )


def test_approved_must_be_boolean():
    with pytest.raises(TypeError):
        RiskAssessment(
            approved=1,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=Decimal("90"),
            reason="Approved"
        )


def test_stop_loss_rejects_non_decimal_value():
    with pytest.raises(TypeError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=90,
            reason="Approved"
        )


def test_approved_assessment_rejects_zero_position_size():
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=0,
            stop_loss=Decimal("90"),
            reason="Approved"
        )


def test_reason_must_be_string():
    with pytest.raises(TypeError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=Decimal("90"),
            reason=123
        )

def test_rejected_assessment_must_have_zero_risk_amount():
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=False,
            risk_amount=Decimal("10"),
            position_size=0,
            stop_loss=None,
            reason="Rejected"
        )

@pytest.mark.parametrize("value", [None, "True", 0])
def test_approved_must_be_boolean(value):
    with pytest.raises(TypeError):
        RiskAssessment(
            approved=value,
            risk_amount=Decimal("100"),
            position_size=10,
            stop_loss=Decimal("90"),
            reason="Approved"
        )

@pytest.mark.parametrize("value", [None, "100", True])
def test_position_size_rejects_invalid_types(value):
    with pytest.raises(TypeError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("100"),
            position_size=value,
            stop_loss=Decimal("90"),
            reason="Approved"
        )


def test_approved_assessment_requires_positive_risk_amount():
    with pytest.raises(ValueError):
        RiskAssessment(
            approved=True,
            risk_amount=Decimal("0"),
            position_size=10,
            stop_loss=Decimal("90"),
            reason="Approved"
        )
