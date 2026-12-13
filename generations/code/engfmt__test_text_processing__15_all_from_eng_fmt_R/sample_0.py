import pytest
from engfmt import all_from_eng_fmt

@pytest.mark.parametrize("eng_input, expected_output", [
    # Basic substitution cases
    ("1mA", "1mA"),
    ("1e-3A", "1mA"),
    ("1ms", "1mS"),
    ("1e-3S", "1mS"),
    ("1ks", "1kS"),
    ("1e3S", "1kS"),
    ("1Gs", "1gS"),
    ("1e9S", "1gS"),
    ("1Ts", "1T"), # Test Tera-
    ("1e12S", "1T"),

    # Surrounding text cases (prefix)
    ("blah 1mA", "blah 1mA"),
    ("prefix_1e-3A", "prefix_1mA"),
    ("start 1Gs", "start 1gS"),

    # Surrounding text cases (suffix)
    ("1e-3A end", "1mA end"),
    ("suffix_1ks", "suffix_1kS"),
    ("1Gs after", "1gS after"),

    # Punctuation handling
    ("1mA.", "1mA."),
    ("1Gs,", "1gS,"),
    ("blah 1e-3A.", "blah 1mA."),

    # Negative numbers
    ("-1mA", "-1mA"),
    ("blah -1e-3A", "blah -1mA"),
    ("-1Gs after", "-1gS after"),

    # Multiple substitutions
    ("two 1mA and 1Gs", "two 1mA and 1gS"),
    ("1e-3A, 1ks, and 1Gs", "1mA, 1kS, and 1gS"),

    # Edge case: input string is just the quantity
    ("1e-6A", "1uA"),
    ("1e-24S", "1yS"),
])
def test_all_from_eng_fmt_basic_replacements(eng_input, expected_output):
    """Test simple and complex substitutions, including surrounding text and negative numbers."""
    assert all_from_eng_fmt(eng_input) == expected_output

def test_all_from_eng_fmt_no_change():
    """Test cases where no engineering notation exists."""
    # Test plain text
    assert all_from_eng_fmt("this is plain text") == "this is plain text"
    # Test numbers without units
    assert all_from_eng_fmt("123 456") == "123 456"
    # Test mixed content without recognized patterns
    assert all_from_eng_fmt("12345") == "12345"

def test_all_from_eng_fmt_complex_scenarios():
    """Test scenarios with complex structures like multiple replacements and spacing."""
    # Multiple substitutions
    text = "I have 1Gs and 1ms of data, and 1us of noise."
    expected = "I have 1gS and 1mS of data, and 1uS of noise."
    assert all_from_eng_fmt(text) == expected

    # Substitution at start/end
    text_start = "1Ts is huge"
    assert all_from_eng_fmt(text_start) == "1T is huge"
    text_end = "This is 1yS"
    assert all_from_eng_fmt(text_end) == "This is 1yS"

    # Substitution with non-alphabetic characters (if the unit was defined without spaces)
    text_mixed = "1e9G,1e6M,1e-3s"
    expected_mixed = "1G,1M,1mS"
    assert all_from_eng_fmt(text_mixed) == expected_mixed
