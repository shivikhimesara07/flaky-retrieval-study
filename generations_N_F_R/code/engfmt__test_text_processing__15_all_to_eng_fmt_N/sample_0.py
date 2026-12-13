import pytest
from unittest.mock import patch, MagicMock, Mock
from re import finditer

# We must import the function under test
from engfmt import all_to_eng_fmt

# Since all_to_eng_fmt relies on internal definitions (embedded_floating_point_notation 
# and quant_to_eng), we must mock the entire module context to isolate the function logic.

# Helper function to create a mock match object
def create_mock_match(start, end, value):
    mock = Mock()
    mock.start = Mock(return_value=start)
    mock.end = Mock(return_value=end)
    mock.group = Mock(return_value=value)
    return mock

@pytest.fixture
def mock_dependencies(mocker):
    """
    Sets up the necessary mocks for embedded_floating_point_notation and quant_to_eng
    before each test.
    """
    # 1. Mock quant_to_eng globally
    mock_quant_to_eng = mocker.patch('engfmt.quant_to_eng')
    
    # 2. Mock the regex object
    mock_regex = Mock()
    
    # We need to ensure that when we call finditer on the mock_regex, 
    # it yields mock match objects.
    def mock_finditer(text):
        # This is the mock iterator that will be consumed by all_to_eng_fmt
        yield from [] 
    
    mock_regex.finditer.side_effect = mock_finditer
    
    # Patch the global regex object
    mocker.patch('engfmt.embedded_floating_point_notation', mock_regex)
    
    return mock_regex, mock_quant_to_eng

def test_no_quantities_present(mock_dependencies):
    """Test case where no numbers are found, the text should be returned unchanged."""
    # Setup: Mock finditer to yield nothing
    mock_regex, _ = mock_dependencies
    mock_regex.finditer.side_effect = lambda text: iter([])

    text = "This is a normal sentence with no quantities."
    result = all_to_eng_fmt(text)
    
    assert result == text
    # Ensure conversion function was never called
    # We can't easily assert 'never called' without patching quant_to_eng itself, 
    # but the logic path (the loop) was not entered.
    
def test_single_quantity_conversion(mock_dependencies):
    """Test case for a single conversion in the middle of the text."""
    
    # Setup: The input text has one quantity "1.234" (index 5 to 10)
    # The conversion changes it to "1.2k"
    
    mock_regex, mock_quant_to_eng = mock_dependencies
    
    # Create the mock match object
    mock_match = create_mock_match(start=5, end=10, value="1.234")
    
    # Configure the mock iterator to yield this single match
    def single_match_iterator(text):
        yield mock_match
    
    mock_regex.finditer.side_effect = single_match_iterator
    
    # Setup the expected return value for quant_to_eng
    mock_quant_to_eng.return_value = "1.2k"
    
    text = "A quantity 1.234 is found."
    result = all_to_eng_fmt(text)
    
    # Expected: "A quantity " + "1.2k" + " is found."
    assert result == "A quantity 1.2k is found."
    
    # Assert the conversion function was called correctly
    mock_quant_to_eng.assert_called_once_with("1.234")

def test_quantity_at_start(mock_dependencies):
    """Test case where the first match starts at index 0."""
    
    mock_regex, mock_quant_to_eng = mock_dependencies
    
    # Mock setup: Quantity at the start (0 to 5)
    mock_match = create_mock_match(start=0, end=5, value="5.0"))
    
    def single_match_iterator(text):
        yield mock_match
    
    mock_regex.finditer.side_effect = single_match_iterator
    
    mock_quant_to_eng.return_value = "5M"
    
    text = "5.0 M is a value."
    result = all_to_eng_fmt(text)
    
    # Expected: "5M" + " is a value."
    assert result == "5M is a value."
    
def test_quantity_at_end(mock_dependencies):
    """Test case where the last match ends at the end of the string."""
    
    mock_regex, mock_quant_to_eng = mock_dependencies
    
    # Mock setup: Quantity at the end (10 to 15)
    mock_match = create_mock_match(start=10, end=15, value="100.0")
    
    def single_match_iterator(text):
        yield mock_match
    
    mock_regex.finditer.side_effect = single_match_iterator
    
    mock_quant_to_eng.return_value = "100K"
    
    text = "The value is 100.0"
    result = all_to_eng_fmt(text)
    
    # Expected: "The value is " + "100K"
    assert result == "The value is 100K"

def test_multiple_conversions(mock_dependencies):
    """Test case with multiple quantities interspersed in the text."""
    
    mock_regex, mock_quant_to_eng = mock_dependencies
    
    # --- Match 1: "1.0" at index 0 to 3
    mock_match_1 = create_mock_match(start=0, end=3, value="1.0")
    
    # --- Match 2: "2.5" at index 15 to 18
    mock_match_2 = create_mock_match(start=15, end=18, value="2.5")
    
    # Configure the iterator to yield both matches in order
    def multi_match_iterator(text):
        yield mock_match_1
        yield mock_match_2
    
    mock_regex.finditer.side_effect = multi_match_iterator

    # Set up return values for the mocks
    mock_quant_to_eng.side_effect = ["1M", "2.5k"]
    
    text = "1.0 m is less than 2.5 m."
    
    result = all_to_eng_fmt(text)
    
    # Expected: (Text before M1) + M1 + (Text between) + M2 + (Text after)
    assert result == "1M m is less than 2.5k m."
    
    # Check that the conversion function was called exactly twice
    assert mock_quant_to_eng.call_args_list == [
        pytest.call("1.0"),
        pytest.call("2.5")
    ]

def test_conversion_with_value_error_handling(mock_dependencies):
    """Test the robustness when quant_to_eng raises a ValueError."""
    
    mock_regex, mock_quant_to_eng = mock_dependencies
    
    # Setup: Match 1 succeeds, Match 2 fails (raises ValueError)
    mock_match_1 = create_mock_match(start=0, end=3, value="1.0")
    mock_match_2 = create_mock_match(start=8, end=11, value="bad.q")
    
    def error_iterator(text):
        yield mock_match_1
        yield mock_match_2
    
    mock_regex.finditer.side_effect = error_iterator
    
    # Set the side effect of quant_to_eng: Success, then Failure
    mock_quant_to_eng.side_effect = ["1M", ValueError]
    
    text = "1.0 m and bad.q."
    
    result = all_to_eng_fmt(text)
    
    # The function logic states that if conversion fails, the original text 
    # (text[start:end]) is used, and conversion is skipped for that segment.
    # Match 1 (1.0) -> 1M
    # Match 2 (bad.q) -> ValueError -> uses original segment "bad.q"
    # Reassembly: "1M" + " and " + "bad.q" + "."
    assert result == "1M and bad.q."
