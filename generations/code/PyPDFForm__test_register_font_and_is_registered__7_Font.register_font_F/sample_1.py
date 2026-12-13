import pytest
from unittest.mock import MagicMock
import io
from PyPDFForm.core.font import Font
# We must import the dependencies that the class under test uses
from ttfonts import TTFont
from ttfonts.errors import TTFError
from pdfmetrics import pdfmetrics

# We need to patch these imports globally for the tests
@pytest.fixture(autouse=True)
def mock_pdf_dependencies(mocker):
    # Mock TTFont creation
    mock_TTFont = mocker.patch('PyPDFForm.core.font.TTFont')
    # Mock pdfmetrics
    mock_pdfmetrics = mocker.patch('PyPDFForm.core.font.pdfmetrics')
    
    # Return the mock TTFont class so we can assert calls on it
    return mock_TTFont

def test_register_font_success(mock_pdf_dependencies):
    """
    Tests that register_font returns True when the font stream is valid 
    and TTFont successfully registers the font.
    """
    font_name = "TestFont"
    # A dummy, valid byte stream
    ttf_stream = b'\x00' * 100

    # Setup the mock TTFont instance to ensure registration succeeds
    # We don't need to worry about the internal state of the TTFont object
    # as long as pdfmetrics.registerFont is called correctly.
    
    # Call the method
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    assert result is True
    
    # 1. Check that TTFont was initialized correctly
    mock_pdf_dependencies.assert_called_once_with(name=font_name, filename=io.BytesIO())
    
    # 2. Check that pdfmetrics.registerFont was called with the resulting TTFont instance
    # The argument passed to registerFont is the instance returned by TTFont()
    mock_pdfmetrics.registerFont.assert_called_once()


def test_register_font_failure_due_to_ttf_error(mock_pdf_dependencies):
    """
    Tests that register_font returns False when TTFError occurs during registration.
    """
    font_name = "BadFont"
    # A dummy stream that would cause a parsing error
    ttf_stream = b'\x01' 

    # Force the mock TTFont constructor to raise TTFError
    mock_pdf_dependencies.side_effect = TTFError("Invalid font data")

    # Call the method
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    assert result is False
    
    # Ensure the registration attempt was made
    mock_pdfmetrics.registerFont.assert_called_once()


def test_register_font_empty_stream_is_failure(mock_pdf_dependencies):
    """
    Tests that register_font handles an empty byte stream, which should trigger TTFError.
    """
    font_name = "EmptyFont"
    ttf_stream = b''

    # Force the mock TTFont constructor to raise TTFError
    mock_pdf_dependencies.side_effect = TTFError("Cannot parse empty stream")

    # Call the method
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    assert result is False
    
    mock_pdfmetrics.registerFont.assert_called_once()
