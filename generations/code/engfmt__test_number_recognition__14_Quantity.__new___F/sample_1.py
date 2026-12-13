import pytest
from engfmt import Quantity

# Note: Since we are unit testing __new__, we are testing how the object is constructed
# based on the input parameters (value, units, ignore_sf).

def test_quantity_new_from_float():
    """Test construction when the input value is a standard float."""
    q = Quantity(10.5)
    assert q.value == 10.5
    assert q.units == ''
    assert not hasattr(q, '_mantissa')

def test_quantity_new_from_int():
    """Test construction when the input value is an integer."""
    q = Quantity(5)
    assert q.value == 5.0
    assert q.units == ''
    assert not hasattr(q, '_mantissa')

def test_quantity_new_from_string_simple():
    """Test construction when input is a simple number string without units."""
    q = Quantity('123')
    assert q.value == 123.0
    assert q.units == ''
    # Check if internal state tracking happened
    assert hasattr(q, '_mantissa')
    assert q._mantissa == '123'

def test_quantity_new_from_string_with_units():
    """Test construction when input is a string representing a value and units (e.g., '12s')."""
    # This test relies on the internal string parsing logic working correctly
    q = Quantity('5s')
    assert q.units == 's'
    # We can't easily assert q.value without knowing the internal definitions
    # but we can assert that the object is properly initialized and has the units.
    assert isinstance(q, Quantity)
    assert q.value == 5.0

def test_quantity_new_from_string_with_scale_factor():
    """Test construction when input includes a scale factor (e.g., '1ns')."""
    # This tests the behavior of the string parsing logic.
    q = Quantity('1ns')
    assert q.units == 'ns'
    assert hasattr(q, '_scale_factor')
    # Check that the numerical value was correctly calculated (1e-9)
    assert q.value == 1e-9

def test_quantity_new_from_string_with_custom_units_arg():
    """Test construction when units are explicitly provided, overriding parsing if units were missing."""
    # This tests the 'units' parameter handling in __new__.
    # If the string value is just '1', and we pass 'm', the units should be 'm'.
    q = Quantity('1', units='m')
    assert q.units == 'm'
    assert q.value == 1.0

def test_quantity_new_from_constant():
    """Test construction when input is a known constant string (e.g., 'pi')."""
    # This relies on the CONSTANTS lookup in engfmt.py
    # We verify that the resulting quantity is correct.
    q = Quantity('pi')
    # Check if the value matches pi (approximately)
    assert abs(q.value - 3.141592653589793) < 1e-12
    assert q.units == ''

def test_quantity_new_raises_error_on_invalid_string():
    """Test that ValueError is raised if the string cannot be parsed as a number or constant."""
    with pytest.raises(ValueError) as excinfo:
        Quantity('definitelynotanumber')
    assert 'not a valid number.' in str(excinfo.value)

def test_quantity_new_handles_ignore_scale_factors():
    """Test the functionality when ignore_sf=True (e.g., '1_s')."""
    # If _ is used as a scale factor marker, and ignore_sf is True, it should be treated as 1.
    q = Quantity('1_s', ignore_sf=True)
    assert q.units == 's'
    assert q.value == 1.0

def test_quantity_new_raises_error_on_mismatched_units():
    """Test that an AssertionError is raised if the input string units conflict with the provided units argument."""
    # If the string is '1ms', and we pass 's', the internal assertion should fire.
    with pytest.raises(AssertionError) as excinfo:
        # Note: This test relies on the internal assertion in the function body
        Quantity('1ms', units='s')
    assert 'mismatched units' in str(excinfo.value)
