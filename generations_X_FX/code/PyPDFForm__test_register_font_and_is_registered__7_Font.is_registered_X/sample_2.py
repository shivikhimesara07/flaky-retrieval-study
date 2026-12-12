import pytest
from unittest.mock import MagicMock
from PyPDFForm.core.font import Font

# We mock the external dependency pdfmetrics.getFont, as it is the core
# mechanism used by Font.is_registered to determine registration status.
# The patch path must point to where the object is *looked up*, 
# which is within PyPDFForm.core.font.

def test_is_registered_when_font_is_registered(mocker):
    """
    Tests that is_registered returns True when pdfmetrics.getFont succeeds.
    """
    # Mock getFont to return a successful object
    mock_get_font = mocker.patch('PyPDFForm.core.font.pdfmetrics.getFont')
    mock_get_font.return_value = MagicMock()

    # Test the function
    assert Font.is_registered("KnownFont") is True
    mock_get_font.assert_called_once_with("KnownFont")

def test_is_registered_when_font_is_not_registered(mocker):
    """
    Tests that is_registered returns False when pdfmetrics.getFont raises KeyError.
    """
    # Mock getFont to raise KeyError
    mock_get_font = mocker.patch('PyPDFForm.core.font.pdfmetrics.getFont')
    mock_get_font.side_effect = KeyError("Font not found")

    # Test the function
    assert Font.is_registered("UnknownFont") is False
    mock_get_font.assert_called_once_with("UnknownFont")

def test_is_registered_with_empty_name(mocker):
    """
    Tests behavior when an empty font name is provided (should likely fail lookup).
    """
    mock_get_font = mocker.patch('PyPDFForm.core.font.pdfmetrics.getFont')
    # Assuming an empty string lookup would result in a KeyError if no empty font is registered
    mock_get_font.side_effect = KeyError("")

    assert Font.is_registered("") is False
