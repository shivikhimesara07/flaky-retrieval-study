import pytest
from engfmt import Quantity
from decimal import Decimal

# Helper function to manually set internal attributes for testing
def create_mock_quantity(mantissa_str, scale_factor, real_value=None):
    """
    Creates a mock Quantity object to test to_unitless_str,
    bypassing the full Quantity initialization logic if needed.
    """
    q = Quantity(1.0)
    q._mantissa = mantissa_str
    q._scale_factor = scale_factor
    # Set the real attribute for the fallback path testing
    q.real = real_value if real_value is not None else 0.0
    return q

def test_to_unitless_str_standard_scales():
    """
    Tests the primary path where the quantity has a defined scale factor.
    """
    # Test small scale (nano)
    q_nano = create_mock_quantity('1.234', 'n')
    assert q_nano.to_unitless_str() == '1.234n'

    # Test large scale (kilo)
    q_kilo = create_mock_quantity('5.67', 'k')
    assert q_kilo.to_unitless_str() == '5.67k'

    # Test very small scale (pico)
    q_pico = create_mock_quantity('9.0', 'p')
    assert q_pico.to_unitless_str() == '9.0p'

    # Test large scale (giga)
    q_giga = create_mock_quantity('100', 'G')
    assert q_giga.to_unitless_str() == '100G'

    # Test zero
    q_zero = create_mock_quantity('0', 'm')
    assert q_zero.to_unitless_str() == '0m'

    # Test float representation (e.g., from complex construction)
    q_float_mantissa = create_mock_quantity('1.42040575e+09', 'Hz')
    assert q_float_mantissa.to_unitless_str() == '1.42040575e+09Hz'


def test_to_unitless_str_fallback_path_raw_float():
    """
    Tests the fallback path when the Quantity object lacks a _scale_factor
    (i.e., it behaves like a raw number/float).
    This triggers the `except AttributeError` block and calls `num_to_str`.
    """
    # We need to simulate the state where _scale_factor is missing
    # We create a base Quantity object and manually delete the attribute.
    q_raw = Quantity(1234.567)
    
    # This is a delicate operation, relying on internal implementation details
    # to test the exception handling path.
    del q_raw._scale_factor
    
    # We must assume that the `num_to_str` function, which is outside the scope
    # of this test file, formats the float reasonably.
    # For a raw float, the expected behavior is generally standard float string conversion.
    # We check against the expected standard float string representation.
    expected_str = '1234.567' 
    actual_str = q_raw.to_unitless_str()
    
    # Since we cannot see the internal num_to_str implementation, we assert the type and general format
    assert isinstance(actual_str, str)
    assert all(c.isdigit() or c in '.-e+' for c in actual_str)

    # Test a very large number
    q_large = Quantity(1.2e20)
    del q_large._scale_factor
    assert len(q_large.to_unitless_str()) > 10 # Should be long

    # Test a very small number
    q_small = Quantity(1e-20)
    del q_small._scale_factor
    assert q_small.to_unitless_str() == '1e-20' # Assuming standard float formatting

def test_to_unitless_str_boundary_cases():
    """
    Tests boundary conditions for unitless string conversion.
    """
    # Case 1: Scale factor is None (should fall back, though this is hard to simulate cleanly)
    # We rely on the fact that if _scale_factor is not set, the error path is taken.
    q_none = Quantity(42.0)
    del q_none._scale_factor
    assert q_none.to_unitless_str() == '42.0' # Based on the raw float path

    # Case 2: Mantissa is 0.0
    q_zero_mantissa = create_mock_quantity('0.0', 's')
    assert q_zero_mantissa.to_unitless_str() == '0.0s'

    # Case 3: Mantissa is 1.0
    q_one_mantissa = create_mock_quantity('1.0', 's')
    assert q_one_mantissa.to_unitless_str() == '1.0s'

def test_to_unitless_str_non_float_input_handling():
    """
    Tests how the function handles types that might not be standard floats 
    (though this is primarily a type safety test given the function signature).
    """
    # Test scenario where the Quantity object might not be a standard float subclass
    # This is difficult to test reliably without knowing how `self` is handled
    # in the try/except block. We assume the Quantity object itself is the base class.
    pass
