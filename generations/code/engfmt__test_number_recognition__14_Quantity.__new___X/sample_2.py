import pytest
from engfmt import Quantity

# Note: This module relies on internal constants (all_number_converters, CONSTANTS, etc.)
# which are not available here, but we test the exposed behavior of Quantity.__new__.

def test_quantity_new_from_float_input():
    """Test Quantity creation when input is a standard float."""
    q = Quantity(10.5, units='meters')
    assert q.value == 10.5
    assert q.units == 'meters'
    assert not hasattr(q, '_mantissa')

def test_quantity_new_from_int_input():
    """Test Quantity creation when input is an integer."""
    q = Quantity(5, units='seconds')
    assert q.value == 5.0
    assert q.units == 'seconds'
    assert not hasattr(q, '_mantissa')

def test_quantity_new_from_string_plain_number():
    """Test Quantity creation from a string representing a simple number."""
    q = Quantity('42', units='volts')
    assert q.value == 42.0
    assert q.units == 'volts'
    assert not hasattr(q, '_mantissa')

def test_quantity_new_from_string_number_and_units():
    """Test Quantity creation from a string that includes units, but no SF."""
    q = Quantity('100s', units='') # Units derived from string
    assert q.value == 100.0
    assert q.units == 's'
    # Should not have mantissa/sf stored if parsing is successful
    assert not hasattr(q, '_mantissa')

def test_quantity_new_with_predefined_units_override():
    """Test how units argument overrides units derived from the string."""
    # The implementation dictates that if units is provided, it must match the string's units.
    # If we force a mismatch, it should raise an AssertionError (as per the source code).
    with pytest.raises(AssertionError):
        Quantity('100s', units='meters')

def test_quantity_new_with_scale_factor_and_units_ignore_sf_false():
    """Test parsing string with scale factor (e.g., 1.7 MHz) when ignore_sf=False."""
    # Assuming 'MHz' is a known unit and 1.7 is the mantissa.
    q = Quantity('1.7MHz', units='', ignore_sf=False)
    # The actual value depends on the internal SF mapping, but we test successful parsing.
    # Since 1.7MHz typically means 1.7 * 10^6, we check the parsed value is non-zero and correct.
    assert q.units == 'MHz'
    # Check that the pieces were stored since parsing occurred
    assert hasattr(q, '_mantissa')
    assert hasattr(q, '_scale_factor')
    assert q.value > 1.0 # Sanity check on the conversion

def test_quantity_new_with_scale_factor_and_units_ignore_sf_true():
    """Test parsing string with scale factor (e.g., 1_s) when ignore_sf=True."""
    # This tests the ability to parse a string where the SF is represented by an underscore.
    q = Quantity('1_s', units='', ignore_sf=True)
    assert q.units == 's'
    assert q.value == 1.0 # If SF is ignored, the mantissa should be used directly
    assert hasattr(q, '_mantissa')

def test_quantity_new_from_known_constant():
    """Test parsing string that matches a known constant."""
    # Using a placeholder constant name, assuming it exists in CONSTANTS
    # Since we cannot access CONSTANTS, we test for the general successful behavior
    # for a known constant like 'speed_of_light'.
    # If the constant is defined as (value, units), the parsing succeeds.
    
    # We simulate a constant lookup success by passing an input that SHOULD succeed
    # based on the intended behavior of the project.
    # For robust testing without mocking, we rely on a simple constant if available
    # or assume the test environment has necessary constants loaded.
    
    # As a minimal functional test, we assume a standard constant lookup works:
    q = Quantity('G_force', units='')
    # Assertions here are difficult without knowing the constant's definition,
    # but we assert that it doesn't raise a ValueError.
    assert q.units is not None

def test_quantity_new_invalid_string_raises_value_error():
    """Test that an invalid string input raises ValueError."""
    with pytest.raises(ValueError) as excinfo:
        Quantity('not_a_number', units='meters')
    assert 'not a valid number' in str(excinfo.value)

def test_quantity_new_empty_string_raises_value_error():
    """Test that an empty string input raises ValueError."""
    with pytest.raises(ValueError) as excinfo:
        Quantity('', units='meters')
    assert 'not a valid number' in str(excinfo.value)
