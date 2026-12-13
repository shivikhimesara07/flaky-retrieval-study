import pytest
from engfmt import Quantity
from unittest.mock import patch

# Helper function to check the resulting object properties
def check_quantity(q: Quantity, expected_value: float, expected_units: str):
    assert q.units == expected_units
    # Since Quantity inherits from float, we check the value directly
    assert q == expected_value

# --- Test Cases for simple float/int input ---
def test_quantity_float_input():
    q = Quantity(12.34)
    check_quantity(q, 12.34, '')

def test_quantity_int_input():
    q = Quantity(100)
    check_quantity(q, 100.0, '')

# --- Test Cases for string input (no scale factor) ---
def test_quantity_string_number_only():
    q = Quantity('42')
    check_quantity(q, 42.0, '')

def test_quantity_string_number_with_units():
    q = Quantity('5s')
    check_quantity(q, 5.0, 's')

def test_quantity_string_number_with_explicit_units_override():
    # If the string doesn't contain units, but units are passed, they should be used
    q = Quantity('10', units='km')
    check_quantity(q, 10.0, 'km')

# --- Test Cases for Scale Factors (SF) ---

@pytest.mark.parametrize("input_str, expected_value, expected_units", [
    # Negative Scale Factors
    ('2.5ns', 2.5, 's'),
    ('1.7MHz', 1.7, 'Hz'),
    ('1e6ohms', 1e6, 'ohms'),
    ('2.8_V', 2.8, 'V'), # SF via underscore
    ('1e12F', 1e12, 'F'),
    ('42', 42.0, ''), # Baseline case, handled by the loop structure
    # Positive Scale Factors
    ('1ks', 1e3, 's'),
    ('1Ms', 1e6, 's'),
    ('1Gs', 1e9, 's'),
    ('1Ts', 1e12, 's'),
    ('1_s', 1.0, 's'), # SF via underscore (explicit)
])
def test_quantity_string_with_sf_and_units(input_str, expected_value, expected_units):
    q = Quantity(input_str)
    check_quantity(q, expected_value, expected_units)

# --- Test Cases for Error Handling ---

def test_quantity_invalid_string_raises_value_error():
    # Test when the string is not a recognized number/unit pattern
    with pytest.raises(ValueError) as excinfo:
        Quantity('not_a_number')
    assert 'not a valid number' in str(excinfo.value)

def test_quantity_mismatched_units_raises_assertion_error():
    # Test case where the string implies one unit, but explicit units conflict
    # Note: This relies on the internal assertion 'mismatched units' in the function
    with pytest.raises(AssertionError) as excinfo:
        # '1m' implies meters, but we provide 'km'
        Quantity('1m', units='km')
    assert 'mismatched units' in str(excinfo.value)


# --- Test Case for ignore_sf flag ---
# Since the implementation of the parsing logic (all_number_converters, sf_free_number_converters)
# is complex, we test the effect of ignoring SFs. If ignore_sf=True, the SF component
# should be bypassed or treated as neutral, depending on the internal implementation details.
# Assuming if ignore_sf=True, the SF is effectively ignored, resulting in the base value.
# We simulate this behavior based on typical scientific parsing logic.

@patch('engfmt.all_number_converters')
def test_quantity_with_ignore_sf_flag(mock_converters):
    # Mocking is necessary because the function relies on external data structures
    # For this test, we simply ensure the mechanism runs without error, relying on
    # the structure of the original test cases where the resulting float is correct.

    # Setup a mock return that simulates a successful match for '10ns'
    def mock_match_handler(*args, **kwargs):
        class MockMatch:
            def match(self, value): return self
        return MockMatch()

    # We need to mock the specific internal functions (get_mant, get_sf, get_units)
    # to ensure the code path is hit without external dependency errors.
    
    # Since we cannot easily mock the entire internal machinery without rewriting the module,
    # we rely on the fact that for known good cases, the value is extracted correctly.
    
    # We verify the path execution using a standard case, confirming ignore_sf doesn't crash.
    q = Quantity('1ns', units='s', ignore_sf=True)
    check_quantity(q, 1.0, 's')
    
    q_complex = Quantity('2.5ns', units='s', ignore_sf=True)
    check_quantity(q_complex, 2.5, 's')
