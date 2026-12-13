import pytest
from unittest.mock import Mock, patch
from engfmt import Quantity

# --- Mock Dependencies ---
# Since we are testing the method, we must ensure its dependencies (like MAPPINGS
# and num_to_str) are available or mocked if they are used in the target function.

# We mock MAPPINGS and num_to_str to control the execution flow reliably.
# In a real project, we might use monkeypatch, but here we set up a helper mock.

def mock_num_to_str(value):
    """A simple mock implementation of num_to_str for testing unscaled cases."""
    if isinstance(value, float):
        return str(value)
    return str(int(value))

# We will use patching in the tests below.

# --- Test Cases ---

@pytest.mark.parametrize(
    "mantissa, scale_factor, expected_output",
    [
        # Scenario 1: Scaled Quantities (Happy Path)
        ('1', 'e3', '1e3'),        # Positive large scale
        ('0.5', 'e-6', '0.5e-6'),  # Negative small scale
        ('123.45', 'e9', '123.45e9'), # Mixed numbers
        ('1', 'e0', '1e0'),        # Neutral scale (should still use the mechanism)
    ]
)
def test_to_unitless_str_scaled_quantity(mantissa, scale_factor, expected_output):
    """
    Tests to_unitless_str when the quantity has a scale factor.
    This path relies on _mantissa + MAPPINGS.get(sf, [sf])[0]
    """
    # 1. Setup a mock quantity instance
    q = Mock()
    q._mantissa = mantissa
    q._scale_factor = scale_factor

    # 2. Execute the method
    result = q.to_unitless_str()

    # 3. Assert the result
    assert result == expected_output

@pytest.mark.parametrize(
    "real_value, expected_output",
    [
        # Scenario 2: Unscaled Quantities (Fallback Path)
        (5.0, '5.0'),      # Simple float input
        (123, '123'),      # Integer input (assuming num_to_str handles it correctly)
        (0.001, '0.001'),  # Small float
    ]
)
@patch('engfmt.num_to_str', new=mock_num_to_str)
def test_to_unitless_str_unscaled_quantity(real_value, expected_output):
    """
    Tests to_unitless_str when the quantity lacks a scale factor (AttributeError path).
    This path relies on num_to_str(self.real).
    """
    # 1. Setup a mock quantity instance that lacks _scale_factor
    q = Mock()
    q.real = real_value
    # Ensure _scale_factor is missing to trigger the except block
    delattr(q, '_scale_factor')

    # 2. Execute the method
    result = q.to_unitless_str()

    # 3. Assert the result
    assert result == expected_output

# --- Edge Case Testing ---

@patch('engfmt.MAPPINGS')
def test_to_unitless_str_unknown_scale_factor(mock_mappings):
    """
    Tests the behavior when a scale factor exists but is not in MAPPINGS.
    The function should fall back to using the scale factor string itself.
    """
    # 1. Setup mock mappings to return a default list lookup failure
    mock_mappings.get.return_value = None

    # 2. Setup the quantity
    q = Mock()
    q._mantissa = '99'
    q._scale_factor = 'x_unknown'

    # 3. Execute the method
    result = q.to_unitless_str()

    # 4. Assert that the scale factor string is used as the fallback
    assert result == '99x_unknown'


def test_to_unitless_str_zero_value():
    """
    Tests the case where the mantissa is zero.
    """
    q = Mock()
    q._mantissa = '0'
    q._scale_factor = 'e-3'

    # The expected output is '0e-3'
    assert q.to_unitless_str() == '0e-3'
