import pytest
from unittest.mock import Mock, MagicMock, patch
import re
from typing import List

# Since the implementation relies on specific objects (embedded_engineering_notation, quant_to_str)
# which are not provided, we must assume they are in the scope of the module being tested (engfmt).
# We will patch these dependencies within the test environment.
from engfmt import all_from_eng_fmt


# --- Mocking Setup ---

def create_mock_match(start_index: int, end_index: int, group_0: str) -> Mock:
    """Helper to create a mock object mimicking re.Match behavior."""
    mock = Mock()
    mock.start = Mock(return_value=start_index)
    mock.end = Mock(return_value=end_index)
    mock.group = Mock(return_value=group_0)
    mock.start_0 = start_index
    mock.end_0 = end_index
    return mock

@pytest.fixture
def mock_dependencies(monkeypatch):
    """
    Fixture to patch the external dependencies required by all_from_eng_fmt.
    This fixture ensures we can control the behavior of finditer and quant_to_str.
    """
    # We must patch the objects *inside* the module 'engfmt'
    mock_quant_to_str = MagicMock()
    mock_finditer = MagicMock()

    # Use monkeypatch to replace the objects in the 'engfmt' module
    with patch('engfmt.quant_to_str', mock_quant_to_str) as m_quant_to_str, \
         patch('engfmt.embedded_engineering_notation.finditer', mock_finditer) as m_finditer:
        yield m_quant_to_str, m_finditer


# --- Test Cases ---

def test_no_matches_found(mock_dependencies):
    """
    Test case where no engineering notation quantities are found in the text.
    The original text should be returned unchanged.
    """
    _, mock_finditer = mock_dependencies
    
    # Configure mock_finditer to yield nothing
    mock_finditer.return_value = []

    text = "This text has no units."
    result = all_from_eng_fmt(text)
    
    assert result == text
    mock_finditer.assert_called()


def test_single_match_at_start(mock_dependencies):
    """
    Test case with one match at the beginning of the text.
    """
    mock_quant_to_str, mock_finditer = mock_dependencies
    
    # Setup: Match found at index 0, ends at index 3. Text "100m".
    mock_match = create_mock_match(start_index=0, end_index=3, group_0="100m")
    mock_finditer.return_value = [mock_match]
    
    # Setup: quant_to_str transforms "100m" to "0.1k"
    mock_quant_to_str.return_value = "0.1k"
    
    text = "100m is the quantity."
    
    # Expected result: The transformed value followed by the rest of the string.
    expected = "0.1k is the quantity."
    
    result = all_from_eng_fmt(text)
    
    assert result == expected
    # Verify the transformation happened
    mock_quant_to_str.assert_called_once_with("100m")


def test_single_match_in_middle(mock_dependencies):
    """
    Test case with one match in the middle of the text, ensuring surrounding text is preserved.
    """
    mock_quant_to_str, mock_finditer = mock_dependencies
    
    # Setup: Match found at index 4, ends at index 8. Text "100m".
    mock_match = create_mock_match(start_index=4, end_index=8, group_0="100m")
    mock_finditer.return_value = [mock_match]
    
    # Setup: quant_to_str transforms "100m" to "0.1k"
    mock_quant_to_str.return_value = "0.1k"
    
    text = "The 100m value is large."
    
    # Expected result: "The " + "0.1k" + " value is large."
    expected = "The 0.1k value is large."
    
    result = all_from_eng_fmt(text)
    
    assert result == expected
    mock_quant_to_str.assert_called_once_with("100m")


def test_multiple_matches(mock_dependencies):
    """
    Test case with multiple matches, ensuring all parts of the text are correctly reconstructed.
    """
    mock_quant_to_str, mock_finditer = mock_dependencies
    
    # Setup: Match 1: "100m" (starts at 0, ends at 3). Transforms to "0.1k"
    m1 = create_mock_match(start_index=0, end_index=3, group_0="100m")
    # Setup: Match 2: "200k" (starts at 10, ends at 14). Transforms to "200k"
    m2 = create_mock_match(start_index=10, end_index=14, group_0="200k")

    # Set up the mock iterators to return the matches in order
    mock_finditer.return_value = [m1, m2]
    
    # Define the transformation results
    mock_quant_to_str.side_effect = ["0.1k", "200k"]
    
    text = "100m and 200k units"
    
    # Expected reconstruction: "0.1k and 200k units"
    expected = "0.1k and 200k units"
    
    result = all_from_eng_fmt(text)
    
    assert result == expected
    assert mock_quant_to_str.call_args_list == [
        call("100m"),
        call("200k")
    ]


def test_text_before_and_after_matches(mock_dependencies):
    """
    Test case ensuring text surrounding the transformed quantities is preserved.
    """
    mock_quant_to_str, mock_finditer = mock_dependencies
    
    # Setup: Match 1: "100m" (starts at 5, ends at 9). Transforms to "0.1k"
    m1 = create_mock_match(start_index=5, end_index=9, group_0="100m")
    mock_finditer.return_value = [m1]
    
    # Setup: Transformation
    mock_quant_to_str.return_value = "0.1k"
    
    text = "The value is 100m"
    
    # Expected reconstruction: "The value is 0.1k"
    expected = "The value is 0.1k"
    
    result = all_from_eng_fmt(text)
    
    assert result == expected


def test_handling_quant_to_str_value_error(mock_dependencies):
    """
    Test case where quant_to_str fails for a match (ValueError).
    The original text segment should be preserved, but processing should continue.
    """
    mock_quant_to_str, mock_finditer = mock_dependencies
    
    # Setup: Match 1: "badunit" (starts at 0, ends at 7).
    mock_match = create_mock_match(start_index=0, end_index=7, group_0="badunit")
    mock_finditer.return_value = [mock_match]
    
    # Configure the mock to raise a ValueError when called
    mock_quant_to_str.side_effect = ValueError("Cannot process this unit.")
    
    text = "badunit followed by text."
    
    # Since the try/except block handles the error by ignoring it and keeping the original match value,
    # the result should be the original text.
    expected = text
    
    result = all_from_eng_fmt(text)
    
    assert result == expected
    mock_quant_to_str.assert_called_once()
