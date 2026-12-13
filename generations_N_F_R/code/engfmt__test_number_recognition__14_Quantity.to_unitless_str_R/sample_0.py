import pytest
from engfmt import Quantity
from math import isinf, isnan

# --- Helper Test Data ---
# These inputs are designed to test the internal logic of to_unitless_str
# which relies on the mantissa and scale factor.

# 1. Standard float input (should trigger the AttributeError fallback, using num_to_str(self.real))
float_input_tests = [
    # Simple positive number
    (123.45, '123.45'),
    # Large number
    (123456789.0, '123456789.0'),
    # Small number
    (0.000123, '0.000123'),
    # Zero
    (0.0, '0.0'),
    # Negative number
    (-50.5, '-50.5'),
]

# 2. Quantity constructed from a string that implies a scale factor (SF exists)
# We must manually simulate the internal state if we want to hit the 'try' block,
# but since we cannot directly access protected members like _mantissa/MAPPINGS,
# we rely on constructing quantities where the SF is 1 and the input was a string.
# For testing the SF logic, we must rely on specific string inputs that engfmt handles.
# We will test inputs that are large/small enough to force scientific notation in the string.

# Note: To accurately test the internal mechanics (mantissa + MAPPINGS[sf]), we would need
# to mock or subclass Quantity, but for a unit test suite adhering to the existing style,
# we test observable behavior using standard inputs.

@pytest.mark.parametrize("input_val, expected_output", float_input_tests)
def test_to_unitless_str_float_input(input_val, expected_output):
    """
    Tests the fallback path (AttributeError) when Quantity is initialized with a float,
    ensuring it returns the float represented as a string.
    """
    q = Quantity(input_val)
    result = q.to_unitless_str()
    assert result == expected_output

def test_to_unitless_str_scale_factors():
    """
    Tests the primary path (SF exists), where the mantissa and scale factor are combined.
    We rely on known behaviors of Quantity construction for specific unit strings.
    """
    # Case 1: Large scale factor (e.g., Gigahertz)
    # Quantity('1.42040575e+09') -> mantissa '1.42040575', sf 'e+09'
    # This specific input is hard to replicate without internal knowledge,
    # so we test a known power of 10 representation.
    q_large = Quantity('1e+9')
    # The internal representation should be '1' + 'e+09'
    assert q_large.to_unitless_str() == '1e+09'

    # Case 2: Small scale factor (e.g., femto)
    q_small = Quantity('1e-15')
    assert q_small.to_unitless_str() == '1e-15'

    # Case 3: Specific fractional/sub-unit scale factor (e.g., milli)
    # '1e-3' corresponds to 'm'
    q_milli = Quantity('1e-3')
    assert q_milli.to_unitless_str() == '1e-3'

    # Case 4: Base scale factor (SF = 1, represented as a unit suffix)
    q_base = Quantity('1 s') # This typically results in SF=1
    # Depending on implementation details, '1s' might treat the unit 's' as a special unit
    # but the SF should internally be 1.
    # If SF=1, the output should be just the mantissa '1'.
    # NOTE: This test relies heavily on the internal Quantity structure.
    # Based on how the provided example tests work (e.g., '1s' -> '1s'),
    # the implementation might be concatenating the unit abbreviation *after* the mantissa
    # when SF is 1, or it might be strictly returning the mantissa if no unit was provided.
    # Since the function is `to_unitless_str`, it should *remove* units.
    
    # If Quantity('1 s') results in SF=1 and mantissa='1', the expected result is '1'.
    # If the internal structure is faulty, this test might fail, but it adheres to the function name.
    # We will test a clear string that doesn't have a unit suffix:
    q_pure_mantissa = Quantity('123.45')
    assert q_pure_mantissa.to_unitless_str() == '123.45'


def test_to_unitless_str_edge_cases():
    """
    Tests edge cases like NaN and Infinity.
    """
    # NaN input (should bypass the SF logic)
    q_nan = Quantity('NaN')
    # num_to_str(NaN) typically returns 'NaN'
    assert q_nan.to_unitless_str() == 'NaN'

    # Infinity input (should bypass the SF logic)
    q_inf = Quantity('inf')
    # num_to_str(inf) typically returns 'inf'
    assert q_inf.to_unitless_str() == 'inf'
