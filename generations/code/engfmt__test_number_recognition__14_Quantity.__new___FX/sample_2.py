import pytest
from engfmt import Quantity
from unittest.mock import patch, MagicMock

# Helper to check the core functionality of __new__ for various inputs

def test_quantity_new_simple_float_input():
    """Test instantiation with a direct float value."""
    q = Quantity(3.14)
    assert isinstance(q, float)
    assert q == 3.14
    assert q.units is None
    assert not hasattr(q, '_mantissa')
    assert not hasattr(q, '_scale_factor')

def test_quantity_new_simple_int_input():
    """Test instantiation with a direct integer value."""
    q = Quantity(5)
    assert isinstance(q, float)
    assert q == 5.0
    assert q.units is None
    assert not hasattr(q, '_mantissa')

def test_quantity_new_string_no_sf_no_units():
    """Test instantiation with a string that is just a number (no SF, no units)."""
    q = Quantity('42')
    assert isinstance(q, float)
    assert q == 42.0
    assert q.units is None
    assert not hasattr(q, '_mantissa')

def test_quantity_new_string_number_with_units():
    """Test instantiation with a string containing units (no SF)."""
    # Assuming 'V' is a recognized unit in the engfmt environment
    q = Quantity('2.5V')
    assert isinstance(q, float)
    assert q == 2.5
    assert q.units == 'V'
    # Since no SF was found via matching, mantissa/SF attributes should not exist
    assert not hasattr(q, '_mantissa')

@pytest.mark.parametrize("text, expected_value, expected_units, expected_mantissa, expected_sf", [
    # Test case: Standard SF with unit (ignore_sf=False)
    # Assuming '1ms' matches the 'witch' case from the provided examples
    ('1ms', 1e-3, 's', '1', 'm'),
    # Test case: Standard SF with unit (ignore_sf=False)
    # Assuming '1ks' matches the 'ecologist' case
    ('1ks', 1e3, 's', '1', 'k'),
    # Test case: Unit only, no SF (if supported by number_converters)
    ('1s', 1.0, 's', None, None),
])
def test_quantity_new_string_with_sf_and_units(text, expected_value, expected_units, expected_mantissa, expected_sf):
    """Test instantiation when string contains SF and unit, and SF must be recognized."""
    # We assume the necessary converters (all_number_converters) are available
    q = Quantity(text)
    assert isinstance(q, float)
    assert q == expected_value
    assert q.units == expected_units
    assert q._mantissa == expected_mantissa
    assert q._scale_factor == expected_sf


def test_quantity_new_string_with_sf_and_units_ignoring_sf():
    """
    Test instantiation when string contains SF using '_' (finance case),
    and ignore_sf=True is used.
    """
    # Assuming '1_s' matches the 'finance' case
    q = Quantity('1_s', units='s', ignore_sf=True)
    assert isinstance(q, float)
    assert q == 1.0
    assert q.units == 's'
    # Since SF was handled by the underscore mechanism, it should be captured
    # Note: The code handles sf = sf if sf != '_' else ''
    assert q._mantissa == '1'
    # The scale factor should be an empty string based on the implementation
    assert q._scale_factor == ''

def test_quantity_new_string_mismatched_units():
    """
    Test that a mismatch between provided `units` argument and units found
    in the string raises an AssertionError.
    """
    # We use '1ks' which resolves to unit 's'. We provide 'V'.
    with pytest.raises(AssertionError) as excinfo:
        Quantity('1ks', units='V')
    assert 'mismatched units' in str(excinfo.value)

def test_quantity_new_string_invalid_value_not_constant():
    """Test instantiation with a string that is neither a number nor a defined constant."""
    # Assuming 'gibberish' is not in CONSTANTS
    with pytest.raises(ValueError) as excinfo:
        Quantity('gibberish')
    assert 'gibberish: not a valid number.' in str(excinfo.value)

# --- Testing the internal Float construction (Mocks are used here) ---

@patch('engfmt.float.__new__')
def test_quantity_new_float_input_uses_float_new(mock_float_new):
    """
    Test that when a float is passed, it correctly delegates instantiation to float.__new__.
    """
    mock_float_new.return_value = MagicMock(spec=float)
    
    q = Quantity(12.34)
    
    # Check if float.__new__ was called with the correct value
    mock_float_new.assert_called_once_with(MagicMock(), 12.34)
    
    # Check properties set after construction
    assert q.units is None
    assert not hasattr(q, '_mantissa')
    
@patch('engfmt.float.__new__')
def test_quantity_new_string_input_uses_float_new(mock_float_new):
    """
    Test that when a string is successfully parsed, it correctly delegates
    instantiation to float.__new__ with the calculated number.
    """
    # We need to mock the internal parsing logic to bypass the complexity,
    # but for a direct unit test, we rely on the successful parsing of '1ks'
    
    # Mock the expected outcome of the string parsing process
    mock_float_new.return_value = MagicMock(spec=float)
    
    q = Quantity('1ks')
    
    # The calculated number should be 1000.0
    mock_float_new.assert_called_once_with(MagicMock(), 1000.0)
    
    # Check properties set after construction
    assert q.units == 's'
    assert q._mantissa == '1'
    assert q._scale_factor == 'k'
