import pytest
from unittest.mock import MagicMock
from engfmt import all_to_eng_fmt
from collections import Iterator

# --- Mocking Setup ---
# Since we cannot import the actual regex pattern or the quant_to_eng function
# without the full project structure, we must mock them thoroughly.

# We assume 'engfmt.py' defines the function and relies on:
# 1. embedded_floating_point_notation (a regex object)
# 2. quant_to_eng (a function)

@pytest.fixture
def mock_dependencies(mocker):
    """Mocks the necessary external dependencies used by all_to_eng_fmt."""
    
    # Mock the quant_to_eng function
    mock_quant_to_eng = mocker.patch('engfmt.quant_to_eng')

    # Mock the regex object (embedded_floating_point_notation)
    # We need a mock that behaves like a regex iterator (finditer)
    mock_regex = MagicMock()
    
    # We must patch the module where embedded_floating_point_notation is defined.
    # Assuming the test runs in the same context as the module import, we patch 'engfmt'.
    mocker.patch('engfmt.embedded_floating_point_notation', mock_regex)

    return mock_regex, mock_quant_to_eng

# Helper class to simulate a regex match object
class MockMatch:
    def __init__(self, start, end, group0):
        self.start = lambda i: start + i
        self.end = lambda i: end + i
        self._group0 = group0
        
    def group(self, i=0):
        return self._group0

    def start(self, i=0):
        return self._group0
    
    def end(self, i=0):
        return self._group0

    def __iter__(self):
        return iter([self])

@pytest.mark.parametrize("input_text, mock_matches, mock_conversion_results, expected_output", [
    # Case 1: No conversions happen (No matches)
    ("Hello world", [], [], "Hello world"),

    # Case 2: Single match in the middle
    ("The value is 123.45", [
        MockMatch(start=13, end=18, group0="123.45")
    ], ["ENG_123.45"], "The value is ENG_123.45"),

    # Case 3: Multiple sequential matches
    ("A 1.1 B 2.2 C 3.3", [
        MockMatch(start=2, end=4, group0="1.1"),
        MockMatch(start=7, end=9, group0="2.2"),
        MockMatch(start=12, end=14, group0="3.3"),
    ], ["ENG_1.1", "ENG_2.2", "ENG_3.3"], "A ENG_1.1 B ENG_2.2 C ENG_3.3"),

    # Case 4: Match at the start and end
    ("10.0 test 20.0", [
        MockMatch(start=0, end=4, group0="10.0"),
        MockMatch(start=9, end=13, group0="20.0")
    ], ["ENG_10.0", "ENG_20.0"], "ENG_10.0 test ENG_20.0"),

    # Case 5: Empty string
    ("", [], [], ""),
])
def test_all_to_eng_fmt_basic_flow(mock_dependencies, input_text, mock_matches, mock_conversion_results, expected_output):
    """Tests the standard sequential conversion process."""
    
    mock_regex, mock_quant_to_eng = mock_dependencies
    
    # Configure the mock regex to yield the desired matches
    mock_regex.finditer.return_value = mock_matches

    # Configure the mock quant_to_eng to return specific replacement strings
    mock_quant_to_eng.side_effect = mock_conversion_results

    result = all_to_eng_fmt(input_text)
    
    assert result == expected_output
    
    # Verify that quant_to_eng was called for every match
    assert mock_quant_to_eng.call_count == len(mock_matches)


def test_all_to_eng_fmt_no_matches(mock_dependencies):
    """Test case where no numbers are found."""
    
    mock_regex, mock_quant_to_eng = mock_dependencies
    
    # Ensure finditer yields nothing
    mock_regex.finditer.return_value = iter([])

    text = "No numbers here."
    
    result = all_to_eng_fmt(text)
    
    assert result == text
    assert mock_quant_to_eng.call_count == 0


def test_all_to_eng_fmt_conversion_error_handling(mocker):
    """
    Test the logic path when quant_to_eng raises a ValueError (which should be ignored).
    """
    
    # Setup mock dependencies
    mock_regex = MagicMock()
    mock_quant_to_eng = mocker.patch('engfmt.quant_to_eng')
    mocker.patch('engfmt.embedded_floating_point_notation', mock_regex)

    # Setup matches: Match 1 is good, Match 2 fails
    match_good = MockMatch(start=0, end=4, group0="1.0")
    match_bad = MockMatch(start=9, end=13, group0="BAD")
    
    mock_regex.finditer.return_value = iter([match_good, match_bad])

    # Setup conversion results: first succeeds, second raises ValueError
    mock_quant_to_eng.side_effect = ["ENG_1.0", ValueError]

    # The expected output should use the successful conversion (ENG_1.0), 
    # and the failed match (BAD) should remain unchanged because the try/except block
    # in all_to_eng_fmt is designed to ignore the error and skip appending the replacement
    # (though the provided implementation structure makes this difficult to test perfectly
    # without seeing the full logic surrounding the `out.append` in the case of error).
    # Based on the provided code:
    # 1. Match 1 (1.0) -> ENG_1.0. out = [text[0:0] + "ENG_1.0"]. start = 4.
    # 2. Match 2 (BAD) -> ValueError. try/except catches it. number remains "BAD".
    #    out = [..., text[4:9] + "BAD"]. start = 13.
    # 3. Final result: ''.join(out) + text[start:]

    # Let's trace the indices:
    # Input: "1.0 junk BAD"
    # Start=0. Match 1 (1.0, 0-4). Conversion: ENG_1.0.
    # out.append(text[0:0] + "ENG_1.0") -> "ENG_1.0"
    # start = 4
    # Match 2 (BAD, 9-13). Conversion fails. number="BAD".
    # out.append(text[4:9] + "BAD") -> " junkBAD"
    # start = 13
    # Final: "ENG_1.0junkBAD" (text[13:] is empty)
    
    text = "1.0 junk BAD"
    expected_output = "ENG_1.0 junkBAD" # Note: The space before junk is preserved in the slice

    result = all_to_eng_fmt(text)
    
    # The logic is complex due to how slicing works when an error occurs.
    # We expect the original text segment (4:9, which is " junk") to be included 
    # before the original number (BAD) if the conversion failed.
    # The structure `out.append(text[start:end] + number)` ensures this.
    assert result == expected_output
    
    # Check that both calls were attempted
    assert mock_quant_to_eng.call_count == 2
