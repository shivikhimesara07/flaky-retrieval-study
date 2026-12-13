import pytest
import os
from unittest.mock import patch
from pypdfform.core.font import Font

# We need to patch the pdfmetrics module which is imported internally by Font.
# We assume pdfmetrics is accessible in the scope where Font is defined, 
# so we patch it where it is used (likely inside PyPDFForm.core.font).

@patch('pypdfform.core.font.pdfmetrics')
def test_is_registered_when_font_is_known(mock_pdfmetrics):
    """Test case where the font name is successfully found."""
    # Configure the mock to simulate successful font retrieval
    mock_pdfmetrics.getFont.return_value = "MockFontData"

    # Instantiate Font (though the method is static, it's good practice to test the class)
    font_instance = Font()

    # Test with a valid font name
    assert font_instance.is_registered("Helvetica") is True

@patch('pypdfform.core.font.pdfmetrics')
def test_is_registered_when_font_is_unknown(mock_pdfmetrics):
    """Test case where the font name is not registered (raises KeyError)."""
    # Configure the mock to simulate a KeyError
    mock_pdfmetrics.getFont.side_effect = KeyError

    font_instance = Font()

    # Test with an unknown font name
    assert font_instance.is_registered("NonExistentFont") is False

@patch('pypdfform.core.font.pdfmetrics')
def test_is_registered_with_empty_string(mock_pdfmetrics):
    """Test case for an empty font name."""
    # Since we don't know what getFont would do with an empty string, 
    # we assume it behaves like an unknown font, or potentially raises an error.
    # Based on the try/except structure, we test the failure path.
    mock_pdfmetrics.getFont.side_effect = KeyError

    font_instance = Font()
    
    assert font_instance.is_registered("") is False

# Test using the class method directly (as it is decorated @staticmethod)
@patch('pypdfform.core.font.pdfmetrics')
def test_is_registered_static_successful(mock_pdfmetrics):
    mock_pdfmetrics.getFont.return_value = "MockFontData"
    
    # Test the static method call directly on the class
    assert Font.is_registered("Arial") is True

@patch('pypdfform.core.font.pdfmetrics')
def test_is_registered_static_failure(mock_pdfmetrics):
    mock_pdfmetrics.getFont.side_effect = KeyError

    # Test the static method call directly on the class
    assert Font.is_registered("GhostFont") is False
