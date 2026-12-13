import pytest
from engfmt import all_to_eng_fmt
from engfmt.exceptions import QuantityError # Added import in case the internal logic uses it

# Helper function to simulate a scenario where quant_to_eng might fail, 
# allowing us to test the error handling path defined in the function docstring.
def mock_quant_to_eng(number):
    if number.startswith("invalid"):
        raise ValueError("Bad quantity")
    # Simple mock implementation for testing structure
    if "MHz" in number:
        return number.replace("MHz", "M")
    return number

# Note: To test the specific error handling path (where quant_to_eng raises ValueError), 
# we must temporarily replace the real quant_to_eng with our mock.
def test_all_to_eng_fmt_basic_conversion():
    """Tests simple conversion of a quantity at the start of the string."""
    # We assume '123.45 MHz' converts to something like '1.23M'
    
    # We need to patch the real quant_to_eng function to ensure deterministic behavior
    from unittest.mock import patch
    
    text = "123.45 MHz measurement"
    
    # Patching the function under test's dependency (quant_to_eng)
    with patch('engfmt.quant_to_eng', side_effect=mock_quant_to_eng):
        # The regex should match "123.45 MHz"
        expected = "1.23M measurement" 
        result = all_to_eng_fmt(text)
        assert result == expected

def test_all_to_eng_fmt_multiple_conversions():
    """Tests conversion of multiple quantities in a single string."""
    from unittest.mock import patch
    
    text = "10.0 GHz and 2.5 MHz."
    
    # Mock implementation: 10.0 GHz -> 10.0 G, 2.5 MHz -> 2.5 M
    def side_effect_quant(match):
        number = match.group(0)
        if "GHz" in number:
            return number.replace("GHz", "G")
        if "MHz" in number:
            return number.replace("MHz", "M")
        return number
    
    with patch('engfmt.quant_to_eng', side_effect=side_effect_quant):
        expected = "10.0 G and 2.5 M."
        result = all_to_eng_fmt(text)
        assert result == expected

def test_all_to_eng_fmt_no_conversion():
    """Tests a string that contains no quantifiable patterns."""
    text = "This is a normal sentence without units."
    result = all_to_eng_fmt(text)
    assert result == text

def test_all_to_eng_fmt_mixed_content():
    """Tests quantities surrounded by non-alphabetic characters."""
    from unittest.mock import patch
    
    # Mock conversion
    def side_effect_quant(match):
        number = match.group(0)
        if "kHz" in number:
            return number.replace("kHz", "k")
        return number
        
    text = "The value is 500kHz."
    
    with patch('engfmt.quant_to_eng', side_effect=side_effect_quant):
        expected = "The value is 500k."
        result = all_to_eng_fmt(text)
        assert result == expected

def test_all_to_eng_fmt_edge_cases_start_and_end():
    """Tests quantities at the very beginning and end of the string."""
    from unittest.mock import patch
    
    # Mock conversion
    def side_effect_quant(match):
        number = match.group(0)
        if "Hz" in number:
            return number.replace("Hz", "H")
        return number

    # Case 1: Start
    text_start = "10.5 Hz and some text"
    with patch('engfmt.quant_to_eng', side_effect=side_effect_quant):
        expected_start = "10.5 H and some text"
        assert all_to_eng_fmt(text_start) == expected_start

    # Case 2: End
    text_end = "Some text 10.5 Hz"
    with patch('engfmt.quant_to_eng', side_effect=side_effect_quant):
        expected_end = "Some text 10.5 H"
        assert all_to_eng_fmt(text_end) == expected_end

def test_all_to_eng_fmt_handles_conversion_failure():
    """
    Tests the specified error handling: if quant_to_eng raises ValueError,
    the original matched text segment is preserved.
    """
    from unittest.mock import patch
    
    text = "A quantity named invalid_unit 100.0 MHz"
    
    # Mock implementation that raises ValueError for the first match
    def side_effect_quant(match):
        number = match.group(0)
        if "invalid" in number:
            raise ValueError("Bad quantity data")
        if "MHz" in number:
            return number.replace("MHz", "M")
        return number

    # The function relies on the iterator, so the second match (100.0 MHz) should succeed.
    # However, since the first match (invalid_unit) fails, it is preserved.
    expected = "A quantity named invalid_unit 100.0 M"
    
    with patch('engfmt.quant_to_eng', side_effect=side_effect_quant):
        result = all_to_eng_fmt(text)
        assert result == expected

def test_all_to_eng_fmt_no_matches():
    """
    Tests the case where the regex finds no floating point notations, 
    ensuring the original string is returned.
    """
    text = "Just plain text."
    result = all_to_eng_fmt(text)
    assert result == text
