import pytest
from unittest.mock import patch
from engfmt import Quantity, MAPPINGS, num_to_str

# Define a mock Quantity class for testing purposes if the real one is not fully available,
# but since the prompt implies we are testing the existing class, we assume the imports are sufficient.
# We must rely on setting internal attributes (which is generally bad practice, but necessary
# when testing internal methods like this).

def test_to_unitless_str_success_standard_mapping():
    """
    Tests that the method returns the correct string when the scale factor
    is found in MAPPINGS.
    """
    # Mock internal state for a known scale factor
    test_sf = 123
    test_mantissa = "1.2345"
    
    # Ensure the mock mapping exists for this test
    MAPPINGS[test_sf] = "exp"
    
    # Create a dummy Quantity instance
    q = Quantity(0.0)
    q._scale_factor = test_sf
    q._mantissa = test_mantissa

    result = q.to_unitless_str()
    
    # Expected result: mantissa + mapped value (e.g., "1.2345exp")
    assert result == "1.2345exp"

def test_to_unitless_str_success_list_mapping():
    """
    Tests that the method correctly handles MAPPINGS returning a list
    (specifically, it takes the first element).
    """
    test_sf = 456
    test_mantissa = "2.718"
    
    # Ensure the mock mapping exists for this test (returns a list)
    MAPPINGS[test_sf] = ["big", "large"]
    
    q = Quantity(0.0)
    q._scale_factor = test_sf
    q._mantissa = test_mantissa

    result = q.to_unitless_str()
    
    # Expected result: mantissa + first element of the list
    assert result == "2.718big"

@patch('engfmt.num_to_str')
def test_to_unitless_str_attribute_error_fallback(mock_num_to_str):
    """
    Tests the fallback mechanism when _scale_factor is missing (AttributeError).
    """
    expected_real_str = "987.65"
    mock_num_to_str.return_value = expected_real_str
    
    # Create a dummy Quantity instance where _scale_factor is deliberately missing
    q = Quantity(0.0)
    # Ensure _scale_factor is not set, leading to AttributeError in the method
    delattr(q, '_scale_factor')

    result = q.to_unitless_str()
    
    # Check that the fallback function was called with the real value
    mock_num_to_str.assert_called_once_with(q.real)
    
    # Check that the returned string matches the mock result
    assert result == expected_real_str

def test_to_unitless_str_default_mapping_fallback():
    """
    Tests the behavior when sf is not found in MAPPINGS, causing MAPPINGS.get(sf, [sf])[0]
    to return the sf itself (as a string representation of the SF).
    """
    test_sf = 777
    test_mantissa = "0.5"
    
    # Ensure no entry exists for test_sf in MAPPINGS
    # (We must assume MAPPINGS is a dictionary of known values, so this test relies on
    # the default behavior of .get() which provides the default value [sf]).
    
    q = Quantity(0.0)
    q._scale_factor = test_sf
    q._mantissa = test_mantissa

    # The default value returned by MAPPINGS.get(test_sf, [test_sf]) is [777].
    # The code then takes [0], which is 777 (an integer).
    # When concatenated with a string (test_mantissa), Python implicitly converts the integer.
    result = q.to_unitless_str()
    
    # Expected: "0.5" + str(777)
    assert result == "0.5777"
