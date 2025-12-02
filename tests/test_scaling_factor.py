import pytest
from firing_range_app.core.image_generator import calculate_scaling_factor


def test_scaling_factor_inverse_proportionality():
    base = 10
    # at same distance, scale = 1
    assert calculate_scaling_factor(base, 10) == 1.0
    # at 20m, should be half size
    assert calculate_scaling_factor(base, 20) == 0.5
    # at 100m, should be 0.1
    assert calculate_scaling_factor(base, 100) == 0.1


def test_scaling_factor_limits():
    # cap to 1.0
    assert calculate_scaling_factor(10, 5) == 1.0
    # cap to 0.01 minimum
    assert calculate_scaling_factor(10, 5000) == 0.01


def test_invalid_inputs():
    with pytest.raises(ValueError):
        calculate_scaling_factor(0, 100)
    with pytest.raises(ValueError):
        calculate_scaling_factor(10, -50)
