import pytest
from engfmt import all_from_eng_fmt, mock_quant_to_str # Assuming a mock is needed for isolation

# NOTE: Since the internal behavior of quant_to_str is not provided,
# we must assume it functions correctly based on the documented
# constraints and that the external tests rely on its deterministic output.
# For these tests, we assume that quant_to_str successfully converts
# '1420405751.786 Hz' to '1.4204 GHz'.

def test_all_from_eng_fmt_single_quantity():
    """Tests the conversion of a single quantity surrounded by text."""
    input_text = "The frequency is 1420405751.786Hz."
    # Expected behavior relies on the assumed conversion:
    expected_output = "The frequency is 1.4204GHz."
    assert all_from_eng_fmt(input_text) == expected_output

def test_all_from_eng_fmt_multiple_quantities():
    """Tests conversion when multiple quantities exist in the text."""
    input_text = "We measure 100MHz, and the temperature is 300K."
    # Assuming 100MHz converts to '0.1 GHz' and 300K converts to '300 K'
    # (The latter might not change, but the mechanism must handle both).
    expected_output = "We measure 0.1G, and the temperature is 300 K."
    assert all_from_eng_fmt(input_text) == expected_output

def test_all_from_eng_fmt_beginning_and_end():
    """Tests quantities at the start and end of the string."""
    input_text = "1.5MHz and the final measurement is 5000000000.00s"
    # Assuming 1.5MHz converts to '1.5M' and 5e9s converts to '5 G'
    expected_output = "1.5M and the final measurement is 5 G"
    assert all_from_eng_fmt(input_text) == expected_output

def test_all_from_eng_fmt_no_quantities():
    """Tests input text containing no quantities."""
    input_text = "This string has no numbers or units."
    assert all_from_eng_fmt(input_text) == input_text

def test_all_from_eng_fmt_empty_string():
    """Tests an empty input string."""
    assert all_from_eng_fmt("") == ""

def test_all_from_eng_fmt_already_eng_format():
    """Tests input where quantities are already in engineering format."""
    # Assuming '1.4204GHz' is treated as a convertible string, but the conversion
    # function should ideally return it unchanged if it's already optimized.
    input_text = "The rate is 1.4204GHz and the time is 0.5M"
    # We assume quant_to_str maintains the format if it's 'clean'.
    expected_output = "The rate is 1.4204GHz and the time is 0.5M"
    assert all_from_eng_fmt(input_text) == expected_output

def test_all_from_eng_fmt_mixed_content_and_conversion():
    """Tests a complex string containing various text segments and multiple conversions."""
    input_text = "Start: 1000K. Middle: 2.5Ghz. End: 5000000s"
    # Assuming conversions: 1000K -> '1k', 2.5Ghz -> '2.5G', 5e6s -> '5M'
    expected_output = "Start: 1k. Middle: 2.5G. End: 5M"
    assert all_from_eng_fmt(input_text) == expected_output

@pytest.mark.parametrize("input_text, expected_output", [
    # Case 1: Quantity that causes ValueError in quant_to_str
    # The code handles this by passing the original string segment through.
    # We simulate this by using a non-standard unit name.
    ("The reading is 12345abc_bad_unit", "The reading is 12345abc_bad_unit"),

    # Case 2: A quantity string that is recognized by the regex but fails conversion
    # (Assuming the regex matches '123Xyz' but quant_to_str fails)
    ("Error check: 123Xyz", "Error check: 123Xyz"),
])
def test_all_from_eng_fmt_value_error_handling(input_text, expected_output):
    """Tests that if quant_to_str raises ValueError, the original text segment is retained."""
    # This test relies on the assumption that the regex matches the quantity,
    # but the internal conversion fails, causing the original string to be appended.
    assert all_from_eng_fmt(input_text) == expected_output
