import pytest
from engfmt import Quantity

# --- Test cases for basic numerical input ---

def test_quantity_from_float():
    """Test initialization with standard float values."""
    q = Quantity(10.5)
    assert q.units == ''
    assert q.value == 10.5

    q = Quantity(-5.0)
    assert q.units == ''
    assert q.value == -5.0

def test_quantity_from_int():
    """Test initialization with integer values."""
    q = Quantity(42)
    assert q.units == ''
    assert q.value == 42.0

# --- Test cases for string parsing (no explicit units) ---

def test_quantity_from_pure_number_string():
    """Test initialization with a string that is just a number."""
    q = Quantity('123.45')
    assert q.units == ''
    assert q.value == 123.45
    # Check internal properties should be None/absent if no parsing occurred
    assert not hasattr(q, '_mantissa')

def test_quantity_from_constant_string():
    """Test initialization using a known constant (e.g., 'pi')."""
    # Assuming pi is a defined constant in engfmt
    q = Quantity('pi')
    assert q.units == ''
    assert q.value == 3.141592653589793

# --- Test cases for string parsing (with units and SF) ---

@pytest.mark.parametrize("input_str, expected_value, expected_units, expected_mantissa, expected_sf", [
    # Standard units
    ("10m", 10.0, 'm', '10', ''),
    ("2.5s", 2.5, 's', '2.5', ''),
    ("5e-3kg", 0.005, 'kg', '5', 'e-3'),
    ("1.7MHz", 1.7, 'MHz', '1.7', ''),

    # Scale factors (SI prefixes)
    ("1ms", 0.001, 'ms', '1', 'm'),
    ("1us", 1e-6, 'us', '1', 'u'),
    ("1ks", 1000.0, 'ks', '1', 'k'),
    ("1Ms", 1e6, 'Ms', '1', 'M'),
    ("1Ts", 1e12, 'Ts', '1', 'T'),

    # Custom/Scientific notation
    ("1e12F", 1e12, 'F', '1', 'e12'),
])
def test_quantity_from_scaled_string(input_str, expected_value, expected_units, expected_mantissa, expected_sf):
    """Test parsing of strings containing SFs and units."""
    q = Quantity(input_str)
    assert q.value == pytest.approx(expected_value)
    assert q.units == expected_units
    assert q._mantissa == expected_mantissa
    assert q._scale_factor == expected_sf

def test_quantity_with_underscore_sf():
    """Test parsing of strings using underscore SF representation (1_s)."""
    q = Quantity("1_s")
    assert q.value == 1.0
    assert q.units == 's'
    assert q._mantissa == '1'
    assert q._scale_factor == '' # Underscore SF is treated as no SF

# --- Test cases for unit overriding ---

def test_quantity_with_explicit_units_override():
    """Test providing an explicit 'units' argument which overrides parsed units."""
    # Input string says 'ms', but we force it to be 's'
    q = Quantity("10ms", units='s')
    assert q.value == 0.01
    assert q.units == 's'
    # Note: The internal mantissa/sf might still reflect the input string,
    # but the unit property must match the provided argument.
    assert q._mantissa == '10'
    assert q._scale_factor == 'm'


# --- Test cases for ignore_sf flag ---

@pytest.mark.parametrize("input_str, ignore_sf, expected_value, expected_units", [
    # ignore_sf=True: 1_s should be treated as 1s (no SF, unit 's')
    ("1_s", True, 1.0, 's'),
    # ignore_sf=False: 1_s should be parsed as SF (no SF, unit 's')
    ("1_s", False, 1.0, 's'), # Since the SF is '_' which maps to '', the result is the same, but the parsing path is different.

    # Standard SI prefix (SF is present)
    ("1ks", True, 1000.0, 'ks'),
    ("1ks", False, 1000.0, 'ks'),

    # Check if non-SI SFs are handled correctly when ignored
    ("1ps", True, 1e-12, 'ps'),
    ("1ps", False, 1e-12, 'ps'),
])
def test_quantity_with_ignore_sf_flag(input_str, ignore_sf, expected_value, expected_units):
    """Test the behavior when ignore_sf is True vs False."""
    q = Quantity(input_str, ignore_sf=ignore_sf)
    assert q.value == pytest.approx(expected_value)
    assert q.units == expected_units


# --- Error Handling Tests ---

def test_quantity_raises_valueerror_on_invalid_string():
    """Test that passing an unparsable string raises ValueError."""
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity("hello world")

def test_quantity_raises_asserterror_on_mismatched_units():
    """Test that providing mismatched units when parsing a string raises an AssertionError."""
    # Input string implies 's', but we force 'm'
    with pytest.raises(AssertionError, match="mismatched units"):
        Quantity("10ms", units='m')

def test_quantity_handles_non_string_and_no_units():
    """Test simple numerical input when no units are provided."""
    q = Quantity(5)
    assert q.value == 5.0
    assert q.units == ''

def test_quantity_handles_empty_units_string():
    """Test initialization when units are explicitly passed as an empty string."""
    q = Quantity(5, units='')
    assert q.value == 5.0
    assert q.units == ''
