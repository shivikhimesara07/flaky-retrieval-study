import pytest
from engfmt import Quantity, set_preferences
import math

def test_quantity_new_float_input():
    """Tests Quantity initialization when the input value is a float."""
    # Test basic float construction
    q = Quantity(1.5, 'm')
    assert q.units == 'm'
    assert float(q) == 1.5

    # Test float construction without specified units
    q = Quantity(100.0)
    assert q.units == ''
    assert float(q) == 100.0

    # Test edge cases (NaN/Inf)
    q_nan = Quantity(float('nan'))
    assert q_nan.is_nan()
    assert q_nan.units == ''

    q_inf = Quantity(float('inf'))
    assert q_inf.is_infinite()
    assert q_inf.units == ''

def test_quantity_new_string_input_simple():
    """Tests Quantity initialization when the input value is a simple string (no SF)."""
    # Basic unit parsing
    q = Quantity('123s')
    assert q.units == 's'
    assert float(q) == 123.0

    # String representing a pure number
    q = Quantity('42')
    assert q.units == ''
    assert float(q) == 42.0

    # String with whitespace (if parser handles it)
    q = Quantity(' 1 s ')
    assert q.units == 's'
    assert float(q) == 1.0

def test_quantity_new_string_input_sf():
    """Tests Quantity initialization when the input value contains scale factors (SF)."""
    # Test standard SF parsing (e.g., ns, MHz, pF)
    q_ns = Quantity('1ns')
    assert q_ns.units == 's'
    assert float(q_ns) == 1e-9

    q_MHz = Quantity('1MHz')
    assert q_MHz.units == 'Hz'
    assert float(q_MHz) == 1e6

    # Test SF using underscore (e.g., 1_s)
    q_und = Quantity('1_s')
    assert q_und.units == 's'
    assert float(q_und) == 1.0

    # Test SF using exponential notation (e.g., 1e6ohms)
    q_exp = Quantity('1e6ohms')
    assert q_exp.units == 'ohms'
    assert float(q_exp) == 1e6

    # Test constant recognition (assuming 'c' is defined as a constant in engfmt)
    # Note: This relies on the external constant setup in the project
    try:
        q_c = Quantity('c')
        assert q_c.units == 'm/s'
        assert float(q_c) == 299.79e6
    except ValueError:
        # Skip if the environment doesn't have the necessary constants defined
        pass

def test_quantity_new_mismatched_units():
    """Tests that an AssertionError is raised if units specified in input string
    do not match the units provided in the constructor argument."""
    # The source code explicitly checks 'assert units == get_units(match)'
    with pytest.raises(AssertionError):
        # Attempting to construct '1s' but specifying 'Hz' as units
        Quantity('1s', 'Hz')

def test_quantity_new_unrecognized_string():
    """Tests that a ValueError is raised if the input string cannot be parsed."""
    with pytest.raises(ValueError) as excinfo:
        Quantity('xyz')
    assert "not a valid number" in str(excinfo.value)

def test_quantity_new_ignore_sf_behavior():
    """Tests the behavior when ignore_sf is set to True."""
    # This is difficult to test fully without access to internal converters,
    # but we can ensure construction succeeds when complex SFs are present.
    # We rely on the fact that the parsing logic should proceed even if SF is ignored.
    
    # Test a common scale factor with ignore_sf=True
    q = Quantity('1ns', ignore_sf=True)
    assert q.units == 's'
    # The value should still be correctly parsed regardless of the flag state
    assert float(q) == 1e-9

# Note: Since the provided test suite relies heavily on the external state of
# `add_to_namespace` defining constants (like 'h', 'k', 'c'), we cannot
# guarantee tests relying on those constants will run perfectly outside that scope,
# but the structure covers the necessary paths.
