import pytest
from unittest.mock import patch
import sys
import os

# Add the parent directory to the path if necessary, though standard imports should handle it.
# Assuming PyPDFForm is accessible via standard Python path setup
try:
    from PyPDFForm.core.font import Font
except ImportError:
    # Fallback for environments where the project structure might be unusual
    # This line is a defensive measure and might need adjustment based on the actual run environment
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from PyPDFForm.core.font import Font


# We need to mock 'pdfmetrics' which is used internally by Font.is_registered.
# We will patch where it is used (in PyPDFForm.core.font)
MOCK_PDFMETRICS_PATH = 'PyPDFForm.core.font.pdfmetrics'


@patch(MOCK_PDFMETRICS_PATH)
def test_is_registered_when_font_is_present(mock_pdfmetrics):
    """Tests that is_registered returns True when pdfmetrics.getFont succeeds."""
    # Configure the mock to return a successful object (which is truthy)
    mock_pdfmetrics.getFont.return_value = "FontObject"

    font_name = "Arial"
    
    # Execute the function under test
    result = Font.is_registered(font_name)

    # Assertions
    assert result is True
    # Verify that the underlying dependency was called correctly
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


@patch(MOCK_PDFMETRICS_PATH)
def test_is_registered_when_font_is_not_present(mock_pdfmetrics):
    """Tests that is_registered returns False when pdfmetrics.getFont raises KeyError."""
    
    # Configure the mock to raise the expected exception
    mock_pdfmetrics.getFont.side_effect = KeyError

    font_name = "NonExistentFont"

    # Execute the function under test
    result = Font.is_registered(font_name)

    # Assertions
    assert result is False
    # Verify that the underlying dependency was called correctly
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


@patch(MOCK_PDFMETRICS_PATH)
def test_is_registered_with_empty_string_input(mock_pdfmetrics):
    """Tests the behavior when an empty string is provided."""
    
    # Depending on how pdfrw/pdfmetrics handle empty strings, this might succeed or fail.
    # We test the scenario where it fails (which is the most robust assumption for a missing resource).
    mock_pdfmetrics.getFont.side_effect = KeyError

    font_name = ""

    # Execute the function under test
    result = Font.is_registered(font_name)

    # Assertions
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


@patch(MOCK_PDFMETRICS_PATH)
def test_is_registered_with_none_input_type_error(mock_pdfmetrics):
    """
    Tests how the function handles non-string input (though type hints suggest this shouldn't happen).
    We test for the resulting behavior based on the internal logic (type checking is usually handled
    by Python or the caller, but we check if the mock handles it gracefully).
    """
    
    # We patch the function to raise a TypeError before it calls getFont, 
    # as calling getFont(None) often raises TypeError in real PDF libraries.
    # This test checks that the function doesn't crash but handles the input type implicitly.
    
    # The function signature specifies font_name: str. If we pass None, the type checker (or the runtime)
    # should fail before or during the call. We test for the immediate result if the runtime allows it.
    
    # We let the standard KeyError path take over, which is the defined failure mechanism.
    mock_pdfmetrics.getFont.side_effect = KeyError 
    font_name = None

    # We expect a TypeError if getFont is strictly typed, but since we are testing the implementation
    # which relies on try/except KeyError, we test what happens if the argument is passed (which is usually
    # a failure state).
    
    with pytest.raises(TypeError):
        # This test relies on the assumption that pdfmetrics.getFont(None) raises TypeError
        Font.is_registered(font_name)
    
    # Since a TypeError was raised, we verify that the function did not reach the successful path.
    # We cannot assert the return value as it raises an exception.
    mock_pdfmetrics.getFont.assert_called_once()
