import pytest
from engfmt import all_from_eng_fmt

@pytest.mark.parametrize(
    "eng_input, expected_output",
    [
        # Basic conversions
        ('1mA', '1mA'),
        ('1e-3A', '1mA'),
        ('1ks', '1ks'), # No change if already in standard format
        ('1e3A', '1kA'),
        ('1Gs', '1Gs'),
        ('1e9A', '1GA'),
        
        # Conversions involving negative scales
        ('-1mA', '-1mA'),
        ('-1e-3A', '-1mA'),
        
        # Embedded quantities (simple cases)
        ('blah 1mA', 'blah 1mA'),
        ('1mA blah', '1mA blah'),
        ('blah 1mA.', 'blah 1mA.'),
        
        # Embedded quantities (multiple matches)
        ('1mA and 1Gs', '1mA and 1Gs'),
        ('1kAs and 1mBs', '1kAs and 1mBs'),
        ('A 1mA B 1Gs C', 'A 1mA B 1Gs C'),
        
        # Edge cases: Start/End of string
        ('1ms', '1ms'),
        ('1Ms', '1Ms'),
        ('1us', '1us'),
        
        # Cases where the quantity is followed by spaces
        ('1mA ', '1mA '),
        
        # Cases involving zero
        ('0kA', '0kA'),
        
        # Test robustness (mixed case, though the docstring implies simple units)
        ('1m a', '1m A'),
    ]
)
def test_all_from_eng_fmt_basic(eng_input, expected_output):
    """Tests basic conversion and surrounding text preservation."""
    assert all_from_eng_fmt(eng_input) == expected_output

# Note: Since the function relies on internal regex and conversion logic,
# we cannot easily test complex failure modes (like non-quantity text) 
# without access to the internals of 'engfmt'. 
# However, we can test that non-matching text is preserved perfectly.

@pytest.mark.parametrize(
    "text_input, expected_output",
    [
        # No quantities present (should return input unchanged)
        ('hello world', 'hello world'),
        ('123 456', '123 456'),
        ('a b c d', 'a b c d'),
        # Non-quantity patterns that might confuse a naive regex
        ('123x456', '123x456'), # Assuming 'x' is not a valid unit suffix
        ('12345', '12345'), # No units
    ]
)
def test_all_from_eng_fmt_no_change(text_input, expected_output):
    """Tests that text without recognized engineering notations remains unchanged."""
    assert all_from_eng_fmt(text_input) == expected_output

# Test specific behavior related to the assumption: 
# "no space between the number and the scale factor"
@pytest.mark.parametrize(
    "eng_input, expected_output",
    [
        # Should not match or convert if there is a space
        ('1 m A', '1 m A'),
        ('1 k s', '1 k s'),
    ]
)
def test_all_from_eng_fmt_space_handling(eng_input, expected_output):
    """Tests that spacing between number/scale and unit is preserved."""
    assert all_from_eng_fmt(eng_input) == expected_output

# Test case for multiple, complex replacements
def test_all_from_eng_fmt_multiple_replacements():
    """Tests a string containing several different quantities."""
    # Input: 10mBs and 1kAs
    # Expected: 10mBs and 1kAs (assuming the input was already in standard form)
    input_text = "A 10mBs and 1kAs reading"
    expected_output = "A 10mBs and 1kAs reading"
    assert all_from_eng_fmt(input_text) == expected_output
    
    # Test conversion mixed with other text
    input_text_2 = "1mA is small, 1GS is large"
    expected_output_2 = "1mA is small, 1Gs is large"
    assert all_from_eng_fmt(input_text_2) == expected_output_2
