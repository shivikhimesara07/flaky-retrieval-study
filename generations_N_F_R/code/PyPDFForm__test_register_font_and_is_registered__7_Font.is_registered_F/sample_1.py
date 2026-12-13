import pytest
from unittest.mock import patch
from PyPDFForm.core.font import Font

# We need to patch the dependency (pdfmetrics) that Font uses internally.
# Since we don't have access to where pdfmetrics is imported within PyPDFForm,
# we assume it is accessible or located in the module where Font is defined.
# For testing purposes, we assume pdfmetrics is part of the scope of the Font module.

# Helper function to patch pdfmetrics.getFont
@pytest.fixture
def mock_pdfmetrics():
    """Patches pdfmetrics.getFont to control font registration behavior."""
    with patch('PyPDFForm.core.font.pdfmetrics.getFont') as mock_getfont:
        yield mock_getfont

def test_is_registered_when_font_exists(mock_pdfmetrics):
    """
    Test case where the font is successfully found by getFont.
    Should return True.
    """
    # Configure the mock to succeed (i.e., not raise KeyError)
    mock_pdfmetrics.return_value = "some font data"

    # Test the method
    result = Font.is_registered("ExistingFontName")

    assert result is True
    mock_pdfmetrics.assert_called_once_with("ExistingFontName")

def test_is_registered_when_font_does_not_exist(mock_pdfmetrics):
    """
    Test case where the font does not exist, causing KeyError.
    Should return False.
    """
    # Configure the mock to fail by raising KeyError
    mock_pdfmetrics.side_effect = KeyError("Font not found")

    # Test the method
    result = Font.is_registered("NonExistentFontName")

    assert result is False
    mock_pdfmetrics.assert_called_once_with("NonExistentFontName")

def test_is_registered_with_empty_string(mock_pdfmetrics):
    """
    Test case for an empty font name.
    Should typically fail the lookup and return False.
    """
    # Assuming that an empty string lookup will fail the registration check
    mock_pdfmetrics.side_effect = KeyError("")

    result = Font.is_registered("")
    
    assert result is False
    mock_pdfmetrics.assert_called_once_with("")

def test_is_registered_with_non_existent_name_different_case(mock_pdfmetrics):
    """
    Test case checking if casing sensitivity is handled (it should be, as getFont is usually case-sensitive).
    """
    # Set up the mock to fail for "NonexistentFont"
    mock_pdfmetrics.side_effect = KeyError("Font not found")

    result = Font.is_registered("nonexistentfont")
    
    assert result is False
    mock_pdfmetrics.assert_called_once_with("nonexistentfont")
