import pytest
from unittest.mock import MagicMock, patch, mock_open
import re
from typing import List, Match

# --- MOCKING DEPENDENCIES ---
# Since we don't have the actual engfmt.py, we must define mocks
# that simulate the behavior required by all_from_eng_fmt.

# Define a minimal structure for the function under test
def all_from_eng_fmt(text):
    """Convert all occurrences of quantities found in text to engineering format
    (This is the function we are testing)
    """
    # We must use the mocked dependencies here
    global embedded_engineering_notation
    global quant_to_str
    
    out = []
    start = 0
    for match in embedded_engineering_notation.finditer(text):
        end = match.start(0)
        number = match.group(0)
        try:
            # This calls the mocked quant_to_str
            number = quant_to_str(number)
        except ValueError:  # pragma: no cover
            # something unexpected happened
            # but this is not essential, so ignore it
            pass
        out.append(text[start:end] + number)
        start = match.end(0)
    return ''.join(out) + text[start:]

# Global placeholders that will be replaced by patch decorators in tests
embedded_engineering_notation: MagicMock = MagicMock()
quant_to_str: MagicMock = MagicMock()

# --- TEST FIXTURES ---

def setup_mock_match(text, match_data: List[tuple]):
    """
    Helper to configure the mock regex object to return specific matches.
    match_data: list of (match_start, match_end, matched_string)
    """
    mock_matches = []
    for start, end, group0 in match_data:
        # Create a mock Match object
        mock_match = MagicMock()
        mock_match.start = lambda: start
        mock_match.end = lambda: end
        mock_match.group = lambda 0: group0
        mock_matches.append(mock_match)
    
    # Configure the mock regex object's finditer method
    mock_regex = MagicMock()
    mock_regex.finditer.return_value = mock_matches
    return mock_regex


# --- PYTEST TESTS ---

@patch('__main__.quant_to_str')
@patch('__main__.embedded_engineering_notation')
def test_no_matches_found(mock_regex, mock_quant_to_str):
    """Test case where no quantities are found in the text."""
    
    # Configure the mock regex to return an empty iterator
    mock_regex.finditer.return_value = []
    
    # Use the actual function with the mocked dependencies
    result = all_from_eng_fmt("This text has no quantities.")
    
    # Assert that the text remains unchanged
    assert result == "This text has no quantities."
    # Assert that no conversions were attempted
    mock_quant_to_str.assert_not_called()

@patch('__main__.quant_to_str')
@patch('__main__.embedded_engineering_notation')
def test_single_match_in_middle(mock_regex, mock_quant_to_str):
    """Test case with a single quantity conversion in the middle."""
    
    text = "The value is 123Meters."
    
    # Setup: The match is '123M', starting at index 13 and ending at index 16.
    mock_matches = [
        MagicMock() 
    ]
    mock_matches[0].start.return_value = 13
    mock_matches[0].end.return_value = 16
    mock_matches[0].group.return_value = "123M"
    
    mock_regex.finditer.return_value = mock_matches
    
    # Setup: The conversion result
    mock_quant_to_str.return_value = "1.23e+06"
    
    # Execute
    result = all_from_eng_fmt(text)
    
    # Expected output: "The value is 1.23e+06eters."
    expected = "The value is 1.23e+06eters."
    assert result == expected
    
    # Assert the conversion happened
    mock_quant_to_str.assert_called_once_with("123M")

@patch('__main__.quant_to_str')
@patch('__main__.embedded_engineering_notation')
def test_multiple_matches(mock_regex, mock_quant_to_str):
    """Test case with multiple quantities converted in sequence."""
    
    text = "A 1kiloB and a 2MilliB."
    
    # Match 1: '1kiloB' (Start: 2, End: 7)
    # Match 2: '2MilliB' (Start: 14, End: 20)
    
    mock_matches = [
        MagicMock(),  # Match 1
        MagicMock()   # Match 2
    ]
    
    # Configure Match 1
    mock_matches[0].start.return_value = 2
    mock_matches[0].end.return_value = 7
    mock_matches[0].group.return_value = "1kiloB"
    
    # Configure Match 2
    mock_matches[1].start.return_value = 14
    mock_matches[1].end.return_value = 20
    mock_matches[1].group.return_value = "2MilliB"
    
    mock_regex.finditer.return_value = mock_matches
    
    # Setup conversions
    mock_quant_to_str.side_effect = ["1e3", "2e-3"]
    
    # Execute
    result = all_from_eng_fmt(text)
    
    # Expected: "A 1e3 and a 2e-3."
    expected = "A 1e3 and a 2e-3."
    assert result == expected
    
    # Assert the conversion was called for both
    assert mock_quant_to_str.call_args_list == [
        call(args="1kiloB"), 
        call(args="2MilliB")
    ]


@patch('__main__.quant_to_str')
@patch('__main__.embedded_engineering_notation')
def test_matches_at_boundaries(mock_regex, mock_quant_to_str):
    """Test case where matches occur at the start and end of the string."""
    
    text = "500kStart and 100MEnd"
    
    # Match 1: '500k' (Start: 0, End: 4)
    # Match 2: '100M' (Start: 12, End: 16)
    
    mock_matches = [
        MagicMock(),  # Match 1
        MagicMock()   # Match 2
    ]
    
    # Configure Match 1 (Start)
    mock_matches[0].start.return_value = 0
    mock_matches[0].end.return_value = 4
    mock_matches[0].group.return_value = "500k"
    
    # Configure Match 2 (End)
    mock_matches[1].start.return_value = 12
    mock_matches[1].end.return_value = 16
    mock_matches[1].group.return_value = "100M"
    
    mock_regex.finditer.return_value = mock_matches
    
    # Setup conversions
    mock_quant_to_str.side_effect = ["5e2", "1e2"]
    
    # Execute
    result = all_from_eng_fmt(text)
    
    # Expected: "5e2Start and 1e2End"
    expected = "5e2Start and 1e2End"
    assert result == expected

@patch('__main__.quant_to_str')
@patch('__main__.embedded_engineering_notation')
def test_quant_conversion_failure_is_ignored(mock_regex, mock_quant_to_str):
    """Test case where quant_to_str raises ValueError, the input text should be preserved."""
    
    text = "A 1badB and 2goodB."
    
    # Match 1: '1badB' (Start: 2, End: 7)
    # Match 2: '2goodB' (Start: 10, End: 16)
    
    mock_matches = [
        MagicMock(),  # Match 1 (Fails)
        MagicMock()   # Match 2 (Succeeds)
    ]
    
    # Configure Match 1 (Fails)
    mock_matches[0].start.return_value = 2
    mock_matches[0].end.return_value = 7
    mock_matches[0].group.return_value = "1badB"
    
    # Configure Match 2 (Succeeds)
    mock_matches[1].start.return_value = 10
    mock_matches[1].end.return_value = 16
    mock_matches[1].group.return_value = "2goodB"
    
    mock_regex.finditer.return_value = mock_matches
    
    # Setup conversions: Match 1 raises ValueError, Match 2 succeeds
    mock_quant_to_str.side_effect = [ValueError, "2e3"]
    
    # Execute
    result = all_from_eng_fmt(text)
    
    # Expected: The first match remains unchanged, the second is converted.
    expected = "A 1badB and 2e3."
    assert result == expected
    
    # Check that the failure was handled gracefully (the text chunk was preserved)
    # Check that the successful conversion still happened
    assert mock_quant_to_str.call_count == 2
