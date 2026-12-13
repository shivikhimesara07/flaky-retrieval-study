import pytest
import math
from engfmt import Quantity, set_preferences, is_str, CONSTANTS, MAPPINGS, sf_free_number_converters, all_number_converters

# Helper function to check if a Quantity object is correctly initialized
def check_quantity(q, expected_value, expected_units):
    assert q.value == pytest.approx(expected_value)
    assert q.units == expected_units

def test_quantity_init_from_float():
    """Test initialization when the input value is a standard float."""
    q = Quantity(1.234, 's')
    check_quantity(q, 1.234, 's')
    assert isinstance(q, float) # Check that it inherits from float

    q = Quantity(0.0, 'm')
    check_quantity(q, 0.0, 'm')

def test_quantity_init_from_string_number_only():
    """Test initialization when the input value is a string representing a number, without units."""
    # Test simple numeric string
    q = Quantity("123.45")
    # When no units are provided, the unit should be None/empty string
    check_quantity(q, 123.45, '')

    # Test integer string
    q = Quantity("500")
    check_quantity(q, 500.0, '')

def test_quantity_init_special_values():
    """Test initialization with NaN and Inf."""
    # NaN
    q_nan = Quantity('NaN', 'Hz')
    assert q_nan.is_nan()
    assert q_nan.units == 'Hz'

    # Inf (positive)
    q_inf = Quantity('inf', 'm')
    assert q_inf.is_infinite()
    assert q_inf.is_signpositive
    assert q_inf.units == 'm'

    # Inf (negative)
    q_ninf = Quantity('-inf', 'm')
    assert q_ninf.is_infinite()
    assert q_ninf.is_signnegative
    assert q_ninf.units == 'm'

def test_quantity_init_from_constants():
    """Test initialization using predefined constants (e.g., 'speed_of_light')."""
    # We rely on the existing test structure's knowledge of constants
    # Test 'c' (speed of light)
    q_c = Quantity('c')
    # Check that the stored value matches the known constant value
    assert q_c.value == pytest.approx(299.79e+6)
    assert q_c.units == 'm/s'

    # Test 'zero_celsius'
    q_zc = Quantity('zero_celsius')
    assert q_zc.value == 273.15
    assert q_zc.units == 'K'

def test_quantity_init_parsing_string_with_scale_factors():
    """Test initialization when the input string contains scale factors (e.g., '1.5ns')."""

    # Test standard SI prefix (k)
    q_k = Quantity('1k', 's')
    check_quantity(q_k, 1000.0, 's')

    # Test micro (u)
    q_u = Quantity('1u', 'F')
    check_quantity(q_u, 1e-6, 'F')

    # Test milli (m)
    q_m = Quantity('1m', 'C')
    check_quantity(q_m, 0.001, 'C')

    # Test giga (G)
    q_g = Quantity('1G', 'Hz')
    check_quantity(q_g, 1e9, 'Hz')

    # Test exponent notation (1e3)
    q_exp = Quantity('1e3', 's')
    check_quantity(q_exp, 1000.0, 's')
    
    # Test explicit underscore scale factor (1_s)
    q_underscore = Quantity('1_s')
    check_quantity(q_underscore, 1.0, 's')


def test_quantity_init_parsing_string_with_complex_unit_format():
    """Test initialization when the input string contains complex unit formats (e.g., '1.5ns')."""

    # Test standard complex unit (e.g., A^2/Hz)
    q_complex = Quantity('1.47E-24 A^2/Hz')
    # The parsing mechanism handles the numerical value (1.47e-24) and extracts the unit string.
    # We check the stored internal attributes since the full parsing is complex.
    assert q_complex.units == 'A^2/Hz'
    assert q_complex.value == pytest.approx(1.47e-24)

    # Test units with mixed case and underscores (e.g., 'as/rt(Hz)')
    q_jitter = Quantity('2.43E-18 s/rt(Hz)')
    assert q_jitter.units == 's/rt(Hz)'
    assert q_jitter.value == pytest.approx(2.43e-18)


def test_quantity_init_error_handling():
    """Test that Quantity.__new__ raises appropriate exceptions on failure."""

    # Case 1: Non-numeric string that is not a defined constant
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity('not_a_number')

    # Case 2: Mismatched units (if units argument is provided during construction)
    # This tests the assertion inside the string parsing logic (units check).
    with pytest.raises(AssertionError, match="mismatched units"):
        # This relies on internal converters which map '1420405751.786' to a specific unit set (e.g., Hz),
        # but we force a conflict by providing 'Ohms'.
        Quantity('1420405751.786 Hz', 'Ohms')

    # Case 3: Unit mismatch if no units are provided initially
    # This is harder to test without mocking the converter structure, but we rely on the existing test framework's robustness.
    # Test case that should fail parsing:
    with pytest.raises(ValueError):
        # Assuming 'x*y = z' is not a recognized constant
        Quantity('x*y = z')
