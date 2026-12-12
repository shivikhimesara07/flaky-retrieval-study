import pytest
from unittest.mock import MagicMock, patch
from PyPDFForm.core.font import Font
# Note: We assume that 'pdfmetrics' is the module where the dependency exists,
# and that Font.is_registered accesses it internally. We must mock the location
# where it is imported by the module being tested.
import sys

# We need to mock the location where pdfmetrics is imported in PyPDFForm.core.font
# Since we don't have the full project structure, we assume a standard Python import path.
# We will patch 'pdfmetrics' globally for the test module.
PDFMETRICS_PATH = 'PyPDFForm.core.font.pdfmetrics'


@pytest.mark.parametrize("font_name, expected_result, mock_behavior", [
    # Case 1: Font is successfully registered (should return True)
    ("Arial", True, lambda: None),
    # Case 2: Font is not registered (should raise KeyError)
    ("NonExistentFont", False, lambda: KeyError),
    # Case 3: Empty string input (should not be registered)
    ("", False, lambda: KeyError),
])
def test_is_registered_various_cases(font_name, expected_result, mock_behavior, mocker):
    """
    Tests Font.is_registered under various conditions by mocking pdfmetrics.
    """
    mock_pdfmetrics = MagicMock()
    
    # Patch pdfmetrics in the module where Font resides
    patcher = patch(PDFMETRICS_PATH, mock_pdfmetrics)
    mock_pdfmetrics_instance = patcher.start()

    try:
        # Configure the mock object to raise the specified exception
        if mock_behavior == lambda: KeyError:
            mock_pdfmetrics_instance.getFont.side_effect = KeyError
        else:
            # If no exception is expected, ensure it doesn't raise
            mock_pdfmetrics_instance.getFont.return_value = None

        # Execute the function under test
        result = Font.is_registered(font_name)

        # Assertions
        assert result == expected_result
        
        # Ensure getFont was called with the correct argument
        mock_pdfmetrics_instance.getFont.assert_called_once_with(font_name)

    finally:
        patcher.stop()


@pytest.mark.parametrize("font_name, expected_exception", [
    # Case 4: Passing None (although type hints suggest str, testing robustness)
    (None, TypeError), 
    # Case 5: Passing an integer (although type hints suggest str, testing robustness)
    (123, TypeError),
])
def test_is_registered_invalid_input_types(font_name, expected_exception, mocker):
    """
    Tests that Font.is_registered handles non-string inputs gracefully
    (or raises expected errors if internal logic relies on type checks).
    
    Note: Since the implementation relies on the behavior of `pdfmetrics.getFont`,
    and we cannot control how `pdfmetrics` handles non-string input without seeing 
    its source, we rely on Python's native type checking if the internal logic 
    is robust, or mock to simulate the resulting failure.
    
    We rely on the fact that `pdfmetrics.getFont` will likely fail if given non-string data.
    We force a mock that simulates this failure (e.g., AttributeError or TypeError).
    """
    mock_pdfmetrics = MagicMock()
    
    # Patch pdfmetrics
    patcher = patch(PDFMETRICS_PATH, mock_pdfmetrics)
    mock_pdfmetrics_instance = patcher.start()

    try:
        # Configure the mock to raise TypeError when getFont is called with non-string input
        mock_pdfmetrics_instance.getFont.side_effect = TypeError
        
        # Execute the function
        with pytest.raises(expected_exception):
            Font.is_registered(font_name)
            
        # Check that the dependency was called
        mock_pdfmetrics_instance.getFont.assert_called_once_with(font_name)

    finally:
        patcher.stop()
