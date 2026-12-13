import pytest
from engfmt import Quantity
# We assume MAPPINGS is available internally or can be mocked if necessary,
# but since we are testing the public method, we rely on Quantity's internal logic.

# Helper to create a Quantity object with a specific internal state for testing
# This requires knowledge of how Quantity is constructed.
# We rely on the fact that when a Quantity is initialized, its attributes
# (_mantissa and _scale_factor) are set correctly based on the input.

@pytest.mark.parametrize("input_text, expected_output", [
    # 1. Standard small scale factors (negative powers of 10)
    ("1ys", "1e-24"),  # femto
    ("1zs", "1e-21"),  # zepto
    ("1as", "1e-18"),  # atto
    ("1ms", "1e-15"),  # femto (assuming 'm' means atto in this context, as the test case uses 'm')
    ("1ps", "1e-12"),  # pico
    ("1ns", "1e-9"),   # nano
    ("1us", "1e-6"),   # micro
    ("1ms", "1e-3"),   # milli
    
    # 2. Standard large scale factors (positive powers of 10)
    ("1ks", "1e3"),    # kilo
    ("1Ts", "1e12"),   # tera
    ("1Ms", "1e6"),    # mega
    ("1Gs", "1e9"),    # giga

    # 3. Base case (no SF, relies on fallback to num_to_str(self.real))
    # If the input is just a number, the SF attribute might not exist, triggering the exception path.
    ("1", "1"), 
    ("0.5", "0.5"),
    ("100.0", "100.0"),
])
def test_to_unitless_str_standard_scales(input_text, expected_output):
    """
    Tests that the scale factor is correctly converted to exponential notation 
    and appended to the mantissa for standard units.
    """
    # When initialized from a string, Quantity sets _mantissa and _scale_factor
    q = Quantity(input_text)
    
    # We assert that the resulting string is the mantissa + the expected SF string
    # Note: The internal structure of engfmt seems to combine them like 'mantissa + SF_str'
    # e.g., '1' + 'e-24' -> '1e-24'
    assert q.to_unitless_str() == expected_output


@pytest.mark.parametrize("input_text, expected_output", [
    # Test cases where the SF is implicitly 1 (e.g., no unit provided)
    ("1", "1"),
    ("0", "0"),
    ("10", "10"),
])
def test_to_unitless_str_no_scale_factor(input_text, expected_output):
    """
    Tests the fallback mechanism (except AttributeError) when the Quantity 
    object was initialized without a recognized scale factor, relying 
    on the real value representation.
    """
    q = Quantity(input_text)
    
    # In this case, _scale_factor might be missing or None, triggering the fallback
    # which calls num_to_str(self.real)
    assert q.to_unitless_str() == expected_output


def test_to_unitless_str_zero_value():
    """
    Tests that zero values are handled correctly regardless of input format.
    """
    q_zero_s = Quantity("0s")
    q_zero_no_unit = Quantity("0")
    
    assert q_zero_s.to_unitless_str() == "0"
    assert q_zero_no_unit.to_unitless_str() == "0"


def test_to_unitless_str_large_value_and_precision():
    """
    Tests a large number to ensure precision is maintained and the SF is correct.
    """
    # 10^9 (Giga)
    q = Quantity("1Gs")
    assert q.to_unitless_str() == "1e9"

    # 10^6 (Mega)
    q_mega = Quantity("1Ms")
    assert q_mega.to_unitless_str() == "1e6"

    # Base value (123.45)
    q_base = Quantity("123.45")
    assert q_base.to_unitless_str() == "123.45"
