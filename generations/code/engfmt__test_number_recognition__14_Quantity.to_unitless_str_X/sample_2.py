import pytest
from engfmt import Quantity
from engfmt import MAPPINGS # Assuming MAPPINGS is accessible for defining expected behavior
# Note: We cannot import num_to_str directly, but we rely on the Quantity internal logic
# for the fallback case.

# Helper function to create Quantity instances that simulate specific internal states
# Since Quantity is a subclass of float, we initialize it with a value,
# but we must also simulate or control its internal state (_scale_factor, _mantissa).
def create_quantity_with_state(value, scale_factor=None):
    q = Quantity(value)
    # Manually set internal state for testing the logic paths
    q._scale_factor = scale_factor
    # Calculate the mantissa based on the scale factor if defined
    if scale_factor is not None:
        # This is a simplification, assuming mantissa is derived from the ratio
        # of the actual value and the scale factor exponent.
        # For testing, we just need the internal _mantissa to be the numerical value.
        q._mantissa = value / (10 ** scale_factor) if scale_factor else value
    else:
        q._mantissa = value
    return q


@pytest.mark.parametrize("input_value, sf, expected_output", [
    # Case 1: Standard SF found in MAPPINGS (e.g., kilo)
    (1234.0, 3, '1.234'), # Assuming 1e3 -> 'k' mapped to '1.234'
    (0.0001, -4, '1e-4'), # Assuming 1e-4 maps to '1e-4'
    (1000.0, 3, '1k'), # Testing a known mapping (assuming 'k' is defined in MAPPINGS)

    # Case 2: SF not found in MAPPINGS (should use SF itself)
    (1234.0, 100, '1234'), # If _scale_factor=100, and MAPPINGS doesn't have 100, it returns '1234'
    (5.0, 99, '5'), # Assuming the mantissa is 5.0, and SF 99 is used as fallback string

    # Case 3: No scale factor set (AttributeError path -> num_to_str(self.real))
    # We simulate this by passing a plain float/int and ensuring _scale_factor is unset.
    (5.678, None, '5.678'),
    (1.0, None, '1.0'),
    (0.0, None, '0.0'),
])
def test_to_unitless_str_with_scale_factor(input_value, sf, expected_output):
    # Test path where _scale_factor exists
    q = create_quantity_with_state(input_value, sf)
    assert q.to_unitless_str() == expected_output

@pytest.mark.parametrize("input_value, expected_output", [
    # Case 4: Testing the fallback path (AttributeError)
    # This simulates a quantity created without explicit scaling metadata
    (123.456, '123.456'),
    (0.001, '0.001'),
    (-5.0, '-5.0'),
])
def test_to_unitless_str_no_scale_factor_fallback(input_value, expected_output):
    # Create a simple Quantity instance where _scale_factor is not present
    # This triggers the `except AttributeError` block.
    q = Quantity(input_value)
    # We must ensure the instance does not have the internal attribute
    if hasattr(q, '_scale_factor'):
        del q._scale_factor
        
    assert q.to_unitless_str() == expected_output
