
import math
import pytest

from trading_lab.domain.models.volume_analysis import (
    VolumeAnalysis,
    VolumeLevel,
)


@pytest.fixture
def valid_volume_analysis():
    return VolumeAnalysis(
        level=VolumeLevel.NORMAL,
        current_volume=1500,
        average_volume=1200.0,
        volume_ratio=1.25,
    )


def test_volume_analysis_is_created_with_valid_data(valid_volume_analysis):
    assert valid_volume_analysis.level == VolumeLevel.NORMAL
    assert valid_volume_analysis.current_volume == 1500
    assert valid_volume_analysis.average_volume == 1200.0
    assert valid_volume_analysis.volume_ratio == 1.25


def test_volume_analysis_accepts_zero_current_volume():
    analysis = VolumeAnalysis(
        level=VolumeLevel.VERY_LOW,
        current_volume=0,
        average_volume=1200.0,
        volume_ratio=0.0,
    )
    assert analysis.current_volume == 0


@pytest.mark.parametrize("level", ["NORMAL", 1, None])
def test_volume_analysis_rejects_invalid_level(level):
    with pytest.raises(TypeError):
        VolumeAnalysis(level, 100, 100.0, 1.0)


@pytest.mark.parametrize("volume", [1.5, "100", None, True])
def test_volume_analysis_rejects_invalid_current_volume(volume):
    with pytest.raises(TypeError):
        VolumeAnalysis(VolumeLevel.NORMAL, volume, 100.0, 1.0)


def test_volume_analysis_rejects_negative_current_volume():
    with pytest.raises(ValueError):
        VolumeAnalysis(VolumeLevel.NORMAL, -1, 100.0, 1.0)


@pytest.mark.parametrize("field", ["average_volume", "volume_ratio"])
@pytest.mark.parametrize("value", ["100", None, True])
def test_volume_analysis_rejects_invalid_numeric_types(field, value):
    data = {
        "level": VolumeLevel.NORMAL,
        "current_volume": 100,
        "average_volume": 100.0,
        "volume_ratio": 1.0,
    }
    data[field] = value

    with pytest.raises(TypeError):
        VolumeAnalysis(**data)


@pytest.mark.parametrize("field", ["average_volume", "volume_ratio"])
def test_volume_analysis_rejects_negative_numeric_values(field):
    data = {
        "level": VolumeLevel.NORMAL,
        "current_volume": 100,
        "average_volume": 100.0,
        "volume_ratio": 1.0,
    }
    data[field] = -1.0

    with pytest.raises(ValueError):
        VolumeAnalysis(**data)


@pytest.mark.parametrize("field", ["average_volume", "volume_ratio"])
@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_volume_analysis_rejects_non_finite_values(field, value):
    data = {
        "level": VolumeLevel.NORMAL,
        "current_volume": 100,
        "average_volume": 100.0,
        "volume_ratio": 1.0,
    }
    data[field] = value

    with pytest.raises(ValueError):
        VolumeAnalysis(**data)


@pytest.mark.parametrize("level", list(VolumeLevel))
def test_volume_analysis_accepts_all_volume_levels(level):
    analysis = VolumeAnalysis(level, 100, 100.0, 1.0)
    assert analysis.level == level


def test_volume_analysis_accepts_integer_numeric_values():
    analysis = VolumeAnalysis(
        VolumeLevel.NORMAL,
        100,
        100,
        2,
    )
    assert analysis.average_volume == 100
    assert analysis.volume_ratio == 2


def test_volume_analysis_accepts_zero_average_volume():
    analysis = VolumeAnalysis(
        VolumeLevel.VERY_LOW,
        0,
        0.0,
        0.0,
    )
    assert analysis.average_volume == 0.0
