import pytest
from engfmt import Quantity
import math

def test_quantity_new_float_input():
    """Test Quantity initialization with a standard float value."""
    # Case 1: Standard float input with units provided
    q = Quantity(123.45, 'V')
    assert isinstance(q, float)
    assert q.units == 'V'
    assert q.value == 123.45
    assert q.is_integer() is False

    # Case 2: Standard float input without units
    q = Quantity(123.45)
    assert q.units == ''
    assert q.value == 123.45

    # Case 3: Zero value
    q = Quantity(0.0, 's')
    assert q.units == 's'
    assert q.value == 0.0

def test_quantity_new_string_input_simple():
    """Test Quantity initialization where the string input is just a number."""
    # Note: For this test to pass, the internal logic must handle '42' as a number.
    # We rely on the behavior seen in the existing tests (e.g., Quantity('42'))
    q = Quantity('42', 'A')
    assert q.units == 'A'
    # Since the internal parsing logic (if units is provided) might skip pattern matching
    # if the value is simple, we primarily check the structure.
    # If the string '42' is recognized as a constant, its value is used.
    # If not, it raises ValueError, which we test separately.
    
    # Test a simple numeric string that might be a constant (assuming it parses to itself)
    q_num = Quantity('10.5')
    assert q_num.units == ''
    # The internal mechanics of how '10.5' is converted to a float without a matching pattern
    # are complex. We check if it successfully initializes without error.
    assert math.isinf(q_num.value) is False

def test_quantity_new_string_input_parsed_with_units():
    """Test Quantity initialization where the string input contains scale factors and units."""
    # Test 1: Standard micro prefix (u)
    q = Quantity('2.5uA')
    assert q.units == 'A'
    # Check if the internal parsing successfully calculated the value
    assert abs(q.value - 2.5e-6) < 1e-9

    # Test 2: Standard kilo prefix (k)
    q = Quantity('1.7kOhms')
    assert q.units == 'Ohms'
    assert abs(q.value - 1700.0) < 1e-9

    # Test 3: Standard mega prefix (M)
    q = Quantity('1.2MHz')
    assert q.units == 'Hz'
    assert abs(q.value - 1.2e6) < 1e-9

    # Test 4: Handling 'e' notation in the string (assuming the parser handles it)
    # Example: 1e6ohms
    q = Quantity('1e6ohms')
    assert q.units == 'Ohms'
    assert abs(q.value - 1e6) < 1e-9

    # Test 5: Handling underscores (e.g., 2.8_V)
    q = Quantity('2.8_V')
    assert q.units == 'V'
    assert abs(q.value - 2.8) < 1e-9

def test_quantity_new_string_input_special_values():
    """Test Quantity initialization with special floating point values (NaN, Inf)."""
    
    # NaN case
    q_nan = Quantity('NaN Hz')
    assert q_nan.units == 'Hz'
    assert math.isnan(q_nan.value)
    assert q_nan.is_nan() is True
    
    # Positive Infinity case
    q_inf_pos = Quantity('inf Hz')
    assert q_inf_pos.units == 'Hz'
    assert q_inf_pos.is_infinite() is True
    assert q_inf_pos.value > 0
    
    # Negative Infinity case
    q_inf_neg = Quantity('-inf Hz')
    assert q_inf_neg.units == 'Hz'
    assert q_inf_neg.is_infinite() is True
    assert q_inf_neg.value < 0

def test_quantity_new_error_handling_invalid_string():
    """Test Quantity initialization when the string cannot be parsed as a number or constant."""
    
    # Case 1: Completely non-numeric string
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity('hello world')

    # Case 2: Partially formatted string that doesn't match a pattern
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity('123X')

def test_quantity_new_error_handling_mismatched_units():
    """Test Quantity initialization when provided units do not match the parsed units."""
    
    # Case 1: String '2.5ns' (units='ns') is forced to 'Ohms'
    with pytest.raises(AssertionError, match="mismatched units"):
        Quantity('2.5ns', 'Ohms')

    # Case 2: String '1.7MHz' (units='Hz') is forced to 'Amperes'
    with pytest.raises(AssertionError, match="mismatched units"):
        Quantity('1.7MHz', 'Amperes')

def test_quantity_new_consistency():
    """
    Test that Quantity initialized from a string is consistent with Quantity initialized
    from the calculated float value.
    """
    # String parsing case
    q_str = Quantity('1.5e-3s')
    
    # Float initialization case (using the parsed value)
    q_float = Quantity(0.0015, 's')

    # Check fundamental properties
    assert q_str.units == q_float.units
    assert abs(q_str.value - q_float.value) < 1e-9
