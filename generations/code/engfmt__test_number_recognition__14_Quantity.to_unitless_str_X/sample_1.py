import pytest
from engfmt import Quantity, MAPPINGS, num_to_str

def test_to_unitless_str_with_scale_factor():
    """
    Tests that Quantity.to_unitless_str correctly returns the mantissa
    combined with the exponential form of the scale factor when an SF is present.
    """
    # Test a small scale factor (micros)
    q_small = Quantity('1us')
    # Assuming 'us' maps to '1e-6' in MAPPINGS
    assert q_small.to_unitless_str() == '1e-6'

    # Test a large scale factor (kilo)
    q_large = Quantity('1ks')
    # Assuming 'k' maps to '1e3' in MAPPINGS
    assert q_large.to_unitless_str() == '1e3'

    # Test another small scale factor (nano)
    q_nano = Quantity('1ns')
    assert q_nano.to_unitless_str() == '1e-9'

    # Test another large scale factor (mega)
    q_mega = Quantity('1Ms')
    assert q_mega.to_unitless_str() == '1e6'

    # Test default scaling (no explicit SF, but internal state might handle it if initialized from string)
    # If initialized from a string with SF, it should work.
    q_default = Quantity('1')
    # Since it lacks an SF, the SF lookup will fail, but if it was instantiated from a simple number,
    # the internal state might lead to the fallback or a specific default.
    # Based on the implementation structure, if SF is None/missing, it should fall back to num_to_str.
    assert q_default.to_unitless_str() == str(1.0)

def test_to_unitless_str_without_scale_factor():
    """
    Tests that Quantity.to_unitless_str falls back to num_to_str(self.real)
    when no scale factor is present (AttributeError path).
    """
    # Test a simple float value
    q_float = Quantity(123.45)
    assert q_float.to_unitless_str() == str(123.45)

    # Test zero
    q_zero = Quantity(0.0)
    assert q_zero.to_unitless_str() == '0.0'

    # Test negative value
    q_negative = Quantity(-5.5)
    assert q_negative.to_unitless_str() == '-5.5'

def test_to_unitless_str_edge_cases():
    """
    Tests specific edge cases for mantissa values.
    """
    # Test mantissa < 1
    q_small_mantissa = Quantity('0.5us')
    assert q_small_mantissa.to_unitless_str() == '0.5e-6'

    # Test mantissa > 1
    q_large_mantissa = Quantity('5.0ks')
    assert q_large_mantissa.to_unitless_str() == '5.0e3'

    # Test integer mantissa
    q_int_mantissa = Quantity('10ks')
    assert q_int_mantissa.to_unitless_str() == '10.0e3'
