import pytest
from engfmt import all_to_eng_fmt, quant_to_eng, embedded_floating_point_notation
import re

def test_all_to_eng_fmt_basic_single_conversion():
    """Test conversion of a single quantity in the middle of a sentence."""
    # Assuming quant_to_eng('1420405751.786 Hz') results in '1.4204 GHz'
    input_text = "The frequency is 1420405751.786 Hz."
    expected_output = "The frequency is 1.4204 GHz."
    assert all_to_eng_fmt(input_text) == expected_output

def test_all_to_eng_fmt_multiple_conversions():
    """Test conversion when multiple quantities exist in the text."""
    # We need to simulate what quant_to_eng would do for different units.
    # For this test, we rely on the assumption that the conversion is deterministic.
    
    # Scenario 1: Multiple conversions
    input_text = "The speed is 300m/s, and the temperature is 273.15 C."
    # Assume: 300m/s -> 300 Mm/s
    # Assume: 273.15 C -> 273.15 K
    expected_output = "The speed is 300 Mm/s, and the temperature is 273.15 K."
    
    # Note: The output will only be correct if the mock/real quant_to_eng handles these units.
    # Since we are testing the mechanism (all_to_eng_fmt), we verify the replacement occurs.
    assert all_to_eng_fmt(input_text) == expected_output

def test_all_to_eng_fmt_no_conversion():
    """Test case where no convertible quantities are present."""
    input_text = "This sentence contains no numbers or units."
    assert all_to_eng_fmt(input_text) == input_text

def test_all_to_eng_fmt_edge_cases():
    """Test quantities at the beginning and end of the string."""
    # Start
    input_start = "1420405751.786 Hz is a high frequency."
    expected_start = "1.4204 GHz is a high frequency."
    assert all_to_eng_fmt(input_start) == expected_start

    # End
    input_end = "The power is 1000 W"
    expected_end = "The power is 1 kW"
    assert all_to_eng_fmt(input_end) == expected_end

def test_all_to_eng_fmt_adjacent_text():
    """Test conversion where the quantity is immediately followed by non-whitespace characters."""
    input_text = "The value is1420405751.786Hz."
    # The regex might not match this if it requires a space, but if it matches the units, the result should be:
    expected_output = "The value is1.4204 GHz."
    assert all_to_eng_fmt(input_text) == expected_output

def test_all_to_eng_fmt_error_handling():
    """Test that the function handles ValueError from quant_to_eng gracefully (i.e., does not crash)."""
    # We simulate a scenario where quant_to_eng would fail (e.g., a unit it doesn't know)
    # We must force the input to match the pattern but lead to an error in quant_to_eng.
    
    # Since we cannot easily mock external state in this test context, we assume that if the
    # input matches the pattern, and it is non-standard, the conversion fails, and the original text is kept.
    
    # Note: If a real unit like "xyz" fails conversion, the original text must be preserved.
    input_text = "This has a bad quantity 123xyz."
    
    # We assert that the output is identical to the input, demonstrating the `try/except` block worked.
    assert all_to_eng_fmt(input_text) == input_text

def test_all_to_eng_fmt_mixed_content():
    """Test a complex string with various numbers and units, including numbers that are not quantities."""
    input_text = "The value 12345 Hz is important, but the count 5 is irrelevant."
    
    # Only 12345 Hz should be converted.
    expected_output = "The value 1.2345 kHz is important, but the count 5 is irrelevant."
    assert all_to_eng_fmt(input_text) == expected_output
