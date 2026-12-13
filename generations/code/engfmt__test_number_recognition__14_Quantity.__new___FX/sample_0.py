import pytest
from engfmt import Quantity

# --- Test Cases for basic input types ---

@pytest.mark.parametrize("input_val, expected_value, expected_units", [
    # Simple numbers
    (10, 10.0, ''),
    (0, 0.0, ''),
    (-5.5, -5.5, ''),
    # Simple string numbers (must match constants)
    ('pi', 3.141592653589793, ''),
    ('e', 2.718281828459045, ''),
])
def test_quantity_from_number(input_val, expected_value, expected_units):
    """Test Quantity creation from basic numbers (float/int) and constants."""
    q = Quantity(input_val)
    assert q.value == expected_value
    assert q.units == expected_units
    assert q.to_unitless_str() == str(expected_value)

# --- Test Cases for string inputs (Parsing and Units) ---

@pytest.mark.parametrize("input_str, expected_value, expected_units", [
    # Simple units
    ('10s', 10.0, 's'),
    ('5 m', 5.0, 'm'),
    ('0.5 kg', 0.5, 'kg'),
    # Scale factors (SI)
    ('1ms', 1e-3, 's'),
    ('1ks', 1e3, 's'),
    ('1Ms', 1e6, 's'),
    ('1Gs', 1e9, 's'),
    # Scale factors (Prefix/Suffix)
    ('2.5ns', 2.5e-9, 's'),
    ('1.7MHz', 1.7e6, 'Hz'),
    # Scientific notation and underscores
    ('1e6ohms', 1e6, 'ohms'),
    ('2.8_V', 2.8, 'V'),
    ('1e12F', 1e12, 'F'),
])
def test_quantity_from_string_with_units(input_str, expected_value, expected_units):
    """Test Quantity creation from strings containing units and scale factors."""
    q = Quantity(input_str)
    assert q.value == pytest.approx(expected_value)
    assert q.units == expected_units
    # Check that the internal parsing correctly captured the components (if applicable)
    if 'ns' in input_str:
        assert q._mantissa == '2.5'
        assert q._scale_factor == 'n'
    if 'Ms' in input_str:
        assert q._mantissa == '1'
        assert q._scale_factor == 'M'

# --- Test Cases for error handling ---

def test_quantity_from_invalid_string():
    """Test that Quantity raises ValueError for unparseable strings."""
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity("not a number")

def test_quantity_from_string_with_mismatched_units():
    """Test that Quantity raises AssertionError when units mismatch the string format."""
    # '1ms' implies seconds, but we provide 'V'
    with pytest.raises(AssertionError, match='mismatched units'):
        Quantity('1ms', units='V')

def test_quantity_from_string_with_unknown_constant():
    """Test that Quantity raises ValueError if the string is not a known constant and not a standard number."""
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity("gibberish")

# --- Test Cases for ignore_sf flag ---

# Note: This requires specific internal knowledge of how the parser handles SFs.
# We rely on the behavior described in the __new__ implementation.

# Since the internal parser logic (sf_free_number_converters) is complex,
# we focus on testing the flag's effect if possible, or use existing examples.

def test_quantity_with_ignore_sf_on_simple_units():
    """
    Test that the ignore_sf flag works for simple inputs (where SF is not necessary).
    This checks the path where ignore_sf is set but the input is a simple number.
    """
    # This test is weak since simple numbers don't trigger the string parser,
    # but it verifies the flag is handled without breaking the simple path.
    q = Quantity(10, ignore_sf=True)
    assert q.value == 10.0
    assert q.units == ''

# --- Test Case for Float Input ---

def test_quantity_from_float_input():
    """Test Quantity creation from a standard float."""
    q = Quantity(3.14)
    assert q.value == 3.14
    assert q.units == ''
    assert q._mantissa is None
    assert q._scale_factor is None
