import pytest
from unittest.mock import patch, MagicMock
from PyPDFForm.core.font import Font
# Note: Although the function under test relies on global 'pdfmetrics', 
# we must patch the internal usage point within the Font module itself.

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_registered(mock_pdfmetrics):
    """
    Test case where the font is successfully found by pdfmetrics.getFont().
    """
    # Setup: Make getFont successfully return something (e.g., a dummy font object)
    mock_pdfmetrics.getFont.return_value = MagicMock()

    # Act
    result = Font.is_registered("RegisteredFont")

    # Assert
    assert result is True
    mock_pdfmetrics.getFont.assert_called_once_with("RegisteredFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_not_registered(mock_pdfmetrics):
    """
    Test case where pdfmetrics.getFont() raises KeyError.
    """
    # Setup: Configure getFont to raise KeyError
    mock_pdfmetrics.getFont.side_effect = KeyError("Font not found")

    # Act
    result = Font.is_registered("NonExistentFont")

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("NonExistentFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_with_empty_string(mock_pdfmetrics):
    """
    Test case using an empty font name.
    """
    # Setup: An empty string should not be a valid font name, so it should raise KeyError
    mock_pdfmetrics.getFont.side_effect = KeyError("Empty font name")

    # Act
    result = Font.is_registered("")

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_case_sensitivity(mock_pdfmetrics):
    """
    Test that the function handles specific naming conventions (e.g., capitalization).
    """
    # Setup: Assume 'TestFont' is registered, but 'testfont' is not.
    
    # Test 1: Registered
    mock_pdfmetrics.getFont.reset_mock()
    mock_pdfmetrics.getFont.return_value = MagicMock()
    assert Font.is_registered("TestFont") is True
    
    # Test 2: Not Registered (lowercase mismatch)
    mock_pdfmetrics.getFont.side_effect = KeyError("No match")
    assert Font.is_registered("testfont") is False
