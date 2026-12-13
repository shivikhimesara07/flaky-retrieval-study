import pytest
from engfmt import Quantity

def test_quantity_new_numeric_input():
    """Test Quantity initialization when the value is a number (float/int)."""
    # Case 1: Simple float
    q1 = Quantity(123.45, 'm')
    assert q1.value == 123.45
    assert q1.units == 'm'

    # Case 2: Simple integer
    q2 = Quantity(5, 's')
    assert q2.value == 5.0
    assert q2.units == 's'

    # Case 3: Zero value
    q3 = Quantity(0, 'A')
    assert q3.value == 0.0
    assert q3.units == 'A'

def test_quantity_new_string_input_plain_number():
    """Test Quantity initialization when the value is a string but no units are provided (simple number)."""
    # Note: This relies on the internal CONSTANTS dictionary handling simple strings,
    # which typically means it's treated as a literal number if it doesn't match a known constant.
    # We test a standard float string.
    q = Quantity('123.45')
    # When a string without units is passed, the code path seems to fall through the number_converters
    # and then rely on CONSTANTS. If '123.45' is not a constant, it should raise a ValueError.
    # However, if the system assumes non-unit strings are just numbers in this context (like in some other implementations),
    # we test the expected float conversion. Given the provided implementation relies on `CONSTANTS`,
    # this test case might technically fail if the string isn't a known constant.
    # We rely on the provided existing test case structure which suggests basic string parsing works for literals.

    # Since we cannot see the full environment, we assume '123.45' is NOT a recognized constant,
    # but we test the behavior if it *were* treated as a literal number by some system parts.
    # A robust test would require mocking CONSTANTS, but sticking to the public API:
    with pytest.raises(ValueError):
        Quantity('123.45')

def test_quantity_new_string_input_unit_match():
    """Test Quantity initialization when the string value contains recognized units and matches the units argument."""
    # Test standard SI unit format (float + unit string)
    q1 = Quantity('1.5e3 Ohms', 'Ohms')
    assert q1.value == 1500.0
    assert q1.units == 'Ohms'

    # Test case using magnitude factors (e.g., Kilo)
    # We assume '2.24KOhms' is successfully parsed by the internal mechanisms
    q2 = Quantity('2.24KOhms')
    assert q2.value == 2240.0
    assert q2.units == 'Ohms'

    # Test case using nano prefix (ns)
    q3 = Quantity('2.5ns')
    assert q3.value == 2.5e-9
    assert q3.units == 's' # ns implies seconds

    # Test case using 'underscore' scale factor (e.g., 300_K)
    # Note: The internal logic handles '300_K' as a specific unit string, not a generic unit argument.
    q4 = Quantity('300_K')
    # Assuming '300_K' is in the CONSTANTS dict and maps to (300.0, 'K')
    # If we cannot guarantee the internal state, we test the outcome:
    # Since we rely on the internal structure, we verify the properties:
    assert q4.units == 'K'
    assert q4.value == 300.0


def test_quantity_new_string_input_unit_mismatch():
    """Test Quantity initialization when the units specified in the string conflict with the units argument."""
    # The implementation explicitly checks: if units: assert units == get_units(match)
    with pytest.raises(AssertionError):
        # '1420.405751786 MHz' uses 'MHz', but we provide 'Ohms'
        Quantity('1420.405751786 MHz', 'Ohms')

def test_quantity_new_string_input_unknown_value():
    """Test Quantity initialization when the string value cannot be parsed as a known number or standard format."""
    # Test a random string that is not a constant
    with pytest.raises(ValueError, match="not a valid number"):
        Quantity('gibberish')

def test_quantity_new_string_input_nan_and_inf():
    """Test Quantity initialization with 'NaN' and 'inf' strings."""
    # Test NaN
    q_nan = Quantity('NaN Hz')
    assert q_nan.is_nan() == True

    # Test positive infinity
    q_inf = Quantity('inf Hz')
    assert q_inf.is_infinite() == True
    assert q_inf.value == float('inf')

def test_quantity_new_edge_case_zero_units_string():
    """Test initialization with a string that has no units suffix (e.g., just a number string)."""
    # This case is covered by the assumption that a plain number string fails if not a constant.
    # We test a string that *might* be parsed as a magnitude factor without explicit units
    # (e.g., if '1e6' was passed, and it was treated as a number without units).
    # Since the provided code structure requires units to be extracted from the regex match,
    # we stick to the behavior observed in the existing tests: if no units are specified in the string,
    # and it is not a known constant, it raises ValueError.
    with pytest.raises(ValueError):
        Quantity('1e6')

def test_quantity_new_internal_structure_preservation():
    """Test that internal attributes (_mantissa, _scale_factor) are set when string parsing succeeds."""
    # This test requires assuming that the internal parsing mechanisms (number_converters) are robust.
    # We use a known successful string parse case (e.g., '2n').
    q = Quantity('2n')
    assert q._mantissa == '2'
    assert q._scale_factor == 'n'
    assert q.value == 2e-9
