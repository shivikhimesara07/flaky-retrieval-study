import pytest
from engfmt import Quantity
# Note: We rely on the existing structure where Quantity initialization 
# implicitly calls __new__ and performs the necessary parsing/validation.

def test_quantity_init_numeric_input():
    """Test initialization when value is a numeric type (float/int)."""
    
    # Test float input
    q1 = Quantity(123.45, 's')
    assert q1.units == 's'
    assert q1.to_unitless_str() == '123.45'
    assert q1 == 123.45
    
    # Test int input
    q2 = Quantity(500, 'Hz')
    assert q2.units == 'Hz'
    assert q2.to_unitless_str() == '500'
    assert q2 == 500.0

def test_quantity_init_string_input_simple():
    """Test initialization with basic string representations (value and units)."""
    
    # Simple value + unit
    q1 = Quantity('123.45s')
    assert q1.units == 's'
    assert q1.to_unitless_str() == '123.45'
    
    # Value followed by space and unit
    q2 = Quantity('123.45 s')
    assert q2.units == 's'
    assert q2.to_unitless_str() == '123.45'
    
    # Value (pure number)
    q3 = Quantity('99')
    assert q3.units == ''
    assert q3.to_unitless_str() == '99'

def test_quantity_init_string_input_scale_factors():
    """Test initialization with various scale factors (e.g., milli, kilo, nano)."""
    
    # Nano
    q1 = Quantity('123ns')
    assert q1.units == 's' # Units should still be 's' if the base unit is implicit
    assert q1.to_unitless_str() == '1.23e-7' # 123 * 1e-9 = 1.23e-7
    
    # Mega
    q2 = Quantity('1.5MHz')
    assert q2.units == 'Hz'
    assert q2.to_unitless_str() == '1.5e6' # 1.5 * 1e6 = 1.5e6
    
    # Kilo (using underscore notation)
    q3 = Quantity('2_kOhms')
    assert q3.units == 'Ohms'
    assert q3.to_unitless_str() == '2000.0' # 2 * 1e3 = 2000

    # Mega with underscore (case insensitive check)
    q4 = Quantity('1M s')
    assert q4.units == 's'
    assert q4.to_unitless_str() == '1e6' # 1 * 1e6 = 1e6

def test_quantity_init_string_input_constants():
    """Test initialization with special constants (NaN, Inf)."""
    
    # NaN
    q_nan = Quantity('NaN Hz')
    assert q_nan.is_nan() == True
    assert q_nan.units == 'Hz'
    
    # Infinity
    q_inf = Quantity('inf Hz')
    assert q_inf.is_infinite() == True
    assert q_inf.units == 'Hz'

def test_quantity_init_error_handling():
    """Test error handling for invalid input."""

    # Invalid number string
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity('abc units')
        
    # Mismatched units (if the internal regex parsing forces a unit)
    # Note: This relies on the strict unit checking logic in __new__
    with pytest.raises(AssertionError, match='mismatched units'):
        # Assume '10m' matches 'm' (milli) but we force 's'
        Quantity('10m', 's')
        
    # Empty string
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity('')

def test_quantity_init_complex_parsing_and_attributes():
    """Test that internal attributes are set correctly during __new__."""
    
    # Case 1: Standard parsing
    q = Quantity('1.5ns')
    # We can't access _mantissa/ _sf directly in a stable way without mocking
    # but we can test the resulting float value and units.
    assert q.units == 's'
    
    # Case 2: Test constants (which set mantissa/sf to None/empty string)
    q_nan = Quantity('NaN Hz')
    assert q_nan.units == 'Hz'

    # Case 3: Numeric input (where _mantissa and _scale_factor should not exist)
    q_num = Quantity(10.5, 'm')
    assert q_num.units == 'm'
    # Accessing the internal attribute should raise an AttributeError if the parsing path was skipped
    with pytest.raises(AttributeError):
        _ = q_num._mantissa
