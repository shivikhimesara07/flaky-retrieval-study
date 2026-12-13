import pytest
from unittest.mock import MagicMock, patch
from itertools import chain

# We assume engfmt.py exists and contains all_from_eng_fmt,
# embedded_engineering_notation, and quant_to_str.
# We must patch the dependencies within the module where all_from_eng_fmt lives.
from engfmt import all_from_eng_fmt

@pytest.fixture
def mock_dependencies(mocker):
    """
    Sets up mocks for the necessary dependencies used by all_from_eng_fmt.
    This patch applies to the scope where all_from_eng_fmt is defined (engfmt).
    """
    mock_regex = MagicMock()
    mock_quant_to_str = MagicMock()

    # Patch the components in the target module 'engfmt'
    mocker.patch('engfmt.embedded_engineering_notation', mock_regex)
    mocker.patch('engfmt.quant_to_str', mock_quant_to_str)
    
    return mock_regex, mock_quant_to_str

def test_all_from_eng_fmt_no_matches(mock_dependencies):
    """Test case where no quantities are found."""
    mock_regex, _ = mock_dependencies
    
    # Configure mock to yield no matches
    mock_regex.finditer.return_value = []

    text = "This is some regular text."
    result = all_from_eng_fmt(text)
    
    assert result == text
    mock_regex.finditer.assert_called_once()

def test_all_from_eng_fmt_empty_input():
    """Test case for an empty input string."""
    # Since the function logic handles start=0 and end=0 if no matches,
    # this should work without complex mocking setup.
    text = ""
    # If no matches are found, the function returns text[start:] which is ""
    assert all_from_eng_fmt(text) == ""

def test_all_from_eng_fmt_single_match_replacement(mock_dependencies):
    """Test case where a single quantity is found and replaced."""
    mock_regex, mock_quant_to_str = mock_dependencies
    
    # Define the match object structure
    # Match object: (group 0, start, end)
    
    # Setup a single match: '123M' is found at index 0, ends at index 4
    mock_match = MagicMock()
    mock_match.group.return_value = "123M"
    mock_match.start.return_value = 0
    mock_match.end.return_value = 4
    
    # Setup the return value of finditer
    mock_regex.finditer.return_value = [mock_match]
    
    # Configure the replacement result
    mock_quant_to_str.return_value = "2.5E+06"
    
    text = "123M some text"
    result = all_from_eng_fmt(text)
    
    # Expected: (text[0:0] + '2.5E+06') + text[4:]
    assert result == "2.5E+06 some text"
    
    # Verify the replacement logic executed
    mock_quant_to_str.assert_called_once_with("123M")

def test_all_from_eng_fmt_multiple_matches_replacement(mock_dependencies):
    """Test case where multiple quantities are found sequentially."""
    mock_regex, mock_quant_to_str = mock_dependencies
    
    # Setup matches:
    # 1. '100G' (start=0, end=4) -> Replaces with '1.0E+09'
    match1 = MagicMock()
    match1.group.return_value = "100G"
    match1.start.return_value = 0
    match1.end.return_value = 4
    
    # 2. '5K' (start=10, end=13) -> Replaces with '5E+03'
    match2 = MagicMock()
    match2.group.return_value = "5K"
    match2.start.return_value = 10
    match2.end.return_value = 13
    
    # Set up the sequence of matches
    mock_regex.finditer.return_value = [match1, match2]
    
    # Configure conversions
    mock_quant_to_str.side_effect = ["1.0E+09", "5E+03"]
    
    text = "100G abc 5K def"
    result = all_from_eng_fmt(text)
    
    # Step 1: 100G replaced -> "1.0E+09 abc 5K def" (start=4)
    # Step 2: 5K replaced -> "1.0E+09 abc 5E+03 def" (start=13)
    
    assert result == "1.0E+09 abc 5E+03 def"
    
    # Check that the conversions happened in order
    assert mock_quant_to_str.call_args_list == [
        call("100G"),
        call("5K")
    ]

def test_all_from_eng_fmt_matches_with_surrounding_text(mock_dependencies):
    """Test case where text exists before and after all matches."""
    mock_regex, mock_quant_to_str = mock_dependencies
    
    # Setup matches:
    # 1. 'X' (start=5, end=6) -> Replaces with 'Y'
    match1 = MagicMock()
    match1.group.return_value = "X"
    match1.start.return_value = 5
    match1.end.return_value = 6
    
    # 2. 'Z' (start=15, end=16) -> Replaces with 'W'
    match2 = MagicMock()
    match2.group.return_value = "Z"
    match2.start.return_value = 15
    match2.end.return_value = 16

    mock_regex.finditer.return_value = [match1, match2]
    mock_quant_to_str.side_effect = ["Y", "W"]
    
    text = "Prefix X Suffix Z End"
    result = all_from_eng_fmt(text)
    
    # Expected: Prefix + Y + Suffix + W + End
    assert result == "Prefix Y Suffix W End"

def test_all_from_eng_fmt_error_handling(mock_dependencies):
    """Test case where quant_to_str raises ValueError (which should be ignored)."""
    mock_regex, mock_quant_to_str = mock_dependencies
    
    # Setup matches:
    # 1. 'Good' (start=0, end=4) -> Replaces with 'GoodResult'
    match1 = MagicMock()
    match1.group.return_value = "Good"
    match1.start.return_value = 0
    match1.end.return_value = 4
    
    # 2. 'Bad' (start=10, end=13) -> Causes ValueError
    match2 = MagicMock()
    match2.group.return_value = "Bad"
    match2.start.return_value = 10
    match2.end.return_value = 13

    mock_regex.finditer.return_value = [match1, match2]
    
    # Configure the conversion sequence: Success, Failure
    mock_quant_to_str.side_effect = ["GoodResult", ValueError]
    
    text = "Good text Bad end"
    
    # The logic dictates:
    # 1. 'Good' is converted to 'GoodResult'. Text becomes 'GoodResult text Bad end' (start=4)
    # 2. 'Bad' conversion fails (ValueError is caught). The original matched text ('Bad') is kept. Text becomes 'GoodResult text Bad end' (start=13)
    
    result = all_from_eng_fmt(text)
    
    # The expected result based on the implementation:
    # 1. out.append(text[0:4] + 'GoodResult') -> "GoodResult"
    # 2. start = 4
    # 3. out.append(text[4:10] + 'Bad') -> " textBad" (if the conversion failed, 'Bad' is the input 'number', which is kept)
    # 4. start = 13
    # 5. Result = 'GoodResult textBad' + ' end'
    
    expected = "GoodResult textBad end"
    assert result == expected
    
    # Verify both conversions were attempted
    assert mock_quant_to_str.call_count == 2
