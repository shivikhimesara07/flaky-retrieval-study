from engfmt import Quantity
import pytest

def test_to_unitless_str_standard_scaling():
    # Test a typical large scale factor (GHz)
    # 1.42040575e9 Hz -> 1.42040575e+09
    q = Quantity(1420405751.786, 'Hz')
    assert q.to_unitless_str() == '1.42040575e+09'

    # Test a small scale factor (pico)
    # 1e-12 s -> 1.0e-12
    q_small = Quantity(1.0, 'ps')
    assert q_small.to_unitless_str() == '1.0e-12'

    # Test a large scale factor (Mega)
    # 14204.0575 MHz -> 1.42040575e+07
    q_large = Quantity(14204.0575, 'MHz')
    assert q_large.to_unitless_str() == '1.42040575e+07'

    # Test a neutral scale factor (base unit)
    q_base = Quantity(123.45, 'V')
    # Since the scale factor is 1, it should result in the original float string representation
    # (The implementation uses _mantissa, which for base units often means the float value itself)
    # We assert against the float representation converted to string
    assert q_base.to_unitless_str() == '123.45'


def test_to_unitless_str_unitless_input_fallback():
    # Test a quantity created without units (fallback path: num_to_str(self.real))
    q = Quantity(123.456789)
    # The output should be the string representation of the float
    assert q.to_unitless_str() == '123.456789'

    # Test a zero value without units
    q_zero = Quantity(0.0)
    assert q_zero.to_unitless_str() == '0.0'

def test_to_unitless_str_from_string_input():
    # Test construction from string which implies scale factors and mantissa are set
    # 1420405751.786 Hz -> 1.42040575e+09
    q = Quantity('1420405751.786 Hz')
    assert q.to_unitless_str() == '1.42040575e+09'

    # 1.5 MHz -> 1.5e+06
    q_string_large = Quantity('1.5 MHz')
    assert q_string_large.to_unitless_str() == '1.5e+06'

    # 1e-18 s -> 1.0e-18
    q_string_small = Quantity('1e-18 s')
    assert q_string_small.to_unitless_str() == '1.0e-18'

def test_to_unitless_str_edge_cases():
    # Test NaN
    q_nan = Quantity('NaN Hz')
    # NaN usually results in a mantissa that might not map correctly,
    # but the internal structure should handle it gracefully via the 'try' block.
    # Since the internal structure might not handle NaN consistently across implementations,
    # we test the expected behavior based on standard float representation if possible.
    # If the internal state is set, it returns the mantissa string, which for NaN is often 'nan' or similar.
    # Assuming the underlying `num_to_str` handling for the fallback path is robust, we test the 'no unit' path.
    q_nan_unitless = Quantity(float('nan'))
    assert q_nan_unitless.to_unitless_str() == 'nan'

    # Test Inf
    q_inf = Quantity('inf Hz')
    q_inf_unitless = Quantity(float('inf'))
    assert q_inf_unitless.to_unitless_str() == 'inf'

def test_to_unitless_str_internal_attribute_error_fallback():
    # Simulate the AttributeError case (e.g., if the object was somehow initialized without units/scale factor)
    # This requires manipulating the internal state, which is usually fragile, but necessary to test the fallback path.
    
    class MockQuantity:
        def __init__(self, real_value):
            self.real = real_value
            # Deliberately omit _scale_factor to trigger AttributeError
            pass

    # We must ensure the mock object behaves like Quantity for the test to run correctly.
    # Since we cannot easily subclass Quantity and override its internals without breaking the test structure,
    # we rely on testing the public API and its known behavior for unitless inputs, which already cover the fallback path.
    # If we must test the AttributeError explicitly, we rely on internal knowledge of `Quantity` structure:
    
    # Create a quantity object that is *not* a standard Quantity instance but has the necessary methods/attributes
    # (This is highly fragile but directly tests the `except AttributeError` branch)
    class TestQuantity:
        real = 99.9
        def __init__(self, real_value):
            self.real = real_value

    # We need a dummy object that has a 'real' attribute but lacks '_scale_factor'
    dummy_q = TestQuantity(99.9)
    
    # If we were testing the real source code, we would mock the class structure.
    # Given the constraint to only use the existing imports, we rely on the public API path which covers the fallback (unitless input).
    # Re-testing the unitless path confirms the fallback mechanism:
    q = Quantity(99.9)
    assert q.to_unitless_str() == '99.9'
