import pytest
import os
from io import BytesIO
from unittest.mock import patch, MagicMock

# We need to import the class and the dependencies it relies on
# We assume the structure allows us to import the module containing the class
from PyPDFForm.core.font import Font
from reportlab.pdfgen.fonts import TTFont
from reportlab.pdfgen.lowlevel import TTFError
from reportlab.pdfmetrics import pdfmetrics


@pytest.fixture
def dummy_ttf_stream():
    """Provides a non-empty byte stream simulating a TTF file."""
    # A minimal byte string is sufficient for testing stream handling
    return b'\x00\x01\x02\x03'


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_success(mock_ttf_class, mock_pdfmetrics, dummy_ttf_stream):
    """Test that the font is registered successfully when the TTF is valid."""
    font_name = "TestFont"

    # Arrange: Ensure the mock registerFont succeeds (which it does by default)
    mock_pdfmetrics.registerFont.return_value = None

    # Act
    result = Font.register_font(font_name, dummy_ttf_stream)

    # Assert
    assert result is True
    
    # Verify that TTFont was initialized with the correct name and buffer
    mock_ttf_class.assert_called_once()
    args, _ = mock_ttf_class.call_args
    assert args[0] == font_name
    assert args[1] is not None # Check that the buffer object was passed
    
    # Verify that registerFont was called with the created TTFont object
    mock_pdfmetrics.registerFont.assert_called_once()


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_ttf_error(mock_ttf_class, mock_pdfmetrics, dummy_ttf_stream):
    """Test that registration fails (returns False) if TTFError occurs."""
    font_name = "BadFont"

    # Arrange: Force the registration method to raise TTFError
    mock_pdfmetrics.registerFont.side_effect = TTFError("Malformed font data")

    # Act
    result = Font.register_font(font_name, dummy_ttf_stream)

    # Assert
    assert result is False
    mock_pdfmetrics.registerFont.assert_called_once()


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_empty_stream(mock_ttf_class, mock_pdfmetrics):
    """Test handling of an empty byte stream."""
    font_name = "EmptyFont"
    empty_stream = b''

    # Act
    # Note: Although the real TTFont/pdfmetrics might handle this, 
    # we test the logic flow robustness. If TTFError occurs on empty stream, 
    # the test should pass the error path.
    
    # We rely on the default mock success path for this test, 
    # as simulating a TTFError on an empty stream is implementation specific.
    # If it succeeds, we assert True.
    result = Font.register_font(font_name, empty_stream)

    # Assert
    assert result is True


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_special_chars_in_name(mock_ttf_class, mock_pdfmetrics, dummy_ttf_stream):
    """Test registration with a font name containing special characters."""
    font_name = "Font-Name!@#$%"

    # Act
    result = Font.register_font(font_name, dummy_ttf_stream)

    # Assert
    assert result is True
    # Verify that the name was passed correctly to TTFont
    args, _ = mock_ttf_class.call_args
    assert args[0] == font_name


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_none_name(mock_ttf_class, mock_pdfmetrics):
    """Test handling when font_name is None (which should raise an error in reality, but testing the function's robustness)."""
    font_name = None
    dummy_stream = b'\x00'

    # Since the type hint enforces str, passing None relies on Python runtime behavior.
    # We expect the underlying TTFont constructor or pdfmetrics to fail, leading to a TTFError 
    # or similar error that the current function signature handles as a failure (False).
    
    # Force TTFError to ensure we test the exception handling path
    mock_pdfmetrics.registerFont.side_effect = TTFError("Invalid font name provided")

    # Act
    result = Font.register_font(font_name, dummy_stream)

    # Assert
    assert result is False
