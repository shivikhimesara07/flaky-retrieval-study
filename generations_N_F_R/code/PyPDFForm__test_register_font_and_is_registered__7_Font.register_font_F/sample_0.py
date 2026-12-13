import pytest
import os
import io
from unittest.mock import patch, MagicMock
from typing import bytes

# We need to mock the external libraries that Font depends on heavily
# TTFont and pdfmetrics are typically part of pypdf/reportlab ecosystem.
# Since we are testing the wrapper function Font.register_font, we must mock these.
# We assume the real Font class resides in PyPDFForm.core.font
# We need to import the Font class, and then patch its internal dependencies.
from PyPDFForm.core.font import Font 

# Mock the dependencies before running tests
# We will patch where the object is *used*, which is inside Font.register_font
# Since Font.register_font is a static method, we can patch it directly on the Font class.

@pytest.fixture
def mock_ttf_stream() -> bytes:
    """A small, non-zero byte stream to simulate a TTF file."""
    return b'\x01\x02\x03\x04'

@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_success(mock_TTFont, mock_pdfmetrics, mock_ttf_stream):
    """Test that register_font successfully registers a font when provided a valid stream."""
    
    # Setup: Ensure the mock registration succeeds
    mock_pdfmetrics.registerFont.return_value = None

    # Execution
    font_name = "TestFont"
    result = Font.register_font(font_name, mock_ttf_stream)

    # Assertions
    assert result is True
    
    # Check that TTFont was initialized correctly
    mock_TTFont.assert_called_once()
    args, _ = mock_TTFont.call_args
    assert args[0] == font_name
    
    # Check that the mock BytesIO object (passed as filename) was used
    assert isinstance(args[1], io.BytesIO)
    
    # Check that pdfmetrics.registerFont was called with the correct TTFont instance
    mock_pdfmetrics.registerFont.assert_called_once()


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_failure_due_to_ttf_error(mock_TTFont, mock_pdfmetrics, mock_ttf_stream):
    """Test that register_font returns False if TTFont initialization/registration raises TTFError."""
    
    # Simulate the TTFError
    class MockTTFError(Exception):
        pass

    # Setup: Make TTFont initialization raise the error
    mock_TTFont.side_effect = MockTTFError("Invalid font structure")

    # Execution
    font_name = "BrokenFont"
    result = Font.register_font(font_name, mock_ttf_stream)

    # Assertions
    assert result is False
    
    # Check that the error was handled correctly
    mock_TTFont.assert_called_once()
    mock_pdfmetrics.registerFont.assert_not_called()


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_failure_due_to_empty_stream(mock_TTFont, mock_pdfmetrics):
    """Test that register_font handles an empty byte stream (which should cause a TTFError)."""
    
    # Simulate the TTFError
    class MockTTFError(Exception):
        pass

    # Setup: Make TTFont initialization raise the error
    mock_TTFont.side_effect = MockTTFError("File is empty")

    # Execution
    font_name = "EmptyFont"
    empty_stream = b''
    result = Font.register_font(font_name, empty_stream)

    # Assertions
    assert result is False
    
    # Check that the error was handled correctly
    mock_TTFont.assert_called_once()
    mock_pdfmetrics.registerFont.assert_not_called()
