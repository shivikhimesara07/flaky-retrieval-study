import pytest
from io import BytesIO
from unittest.mock import MagicMock, patch

# Assuming TTFError and pdfmetrics are accessible or mockable
# Since we don't have the full library structure, we mock the required external names.

# Import the class under test
from PyPDFForm.core.font import Font

# Define a mock exception that the underlying PDF library might raise
class TTFError(Exception):
    """Mock exception for TTF registration failure."""
    pass

# We need to patch the external dependencies used inside Font.register_font
# Specifically: pdfmetrics and TTFont
@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_success(MockTTFont, MockPdfMetrics):
    """Tests that register_font returns True when registration succeeds."""
    
    # Setup mock behavior: MockPdfMetrics.registerFont does not raise an error.
    MockPdfMetrics.registerFont.return_value = None

    # Dummy data stream
    dummy_ttf_stream = b"fake_ttf_data"
    font_name = "TestFont"

    # Call the method under test
    result = Font.register_font(font_name, dummy_ttf_stream)

    # Assertions
    assert result is True

    # Check that the dependencies were called correctly
    # 1. Check if TTFont was initialized with the correct name and the BytesIO object
    MockTTFont.assert_called_once()
    
    # The second argument to TTFont should be the BytesIO buffer created internally
    # We check if the call was made, confirming the flow
    
    # 2. Check if pdfmetrics.registerFont was called with the created TTFont object
    # The actual TTFont object created is the first positional argument to registerFont
    assert MockPdfMetrics.registerFont.called
    
    # Ensure the internal buffer was handled (closed)
    # Since BytesIO is created internally, we rely on the function's successful execution.


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_ttf_error(MockTTFont, MockPdfMetrics):
    """Tests that register_font returns False when TTF registration fails."""
    
    # Setup mock behavior: MockPdfMetrics.registerFont raises TTFError
    MockPdfMetrics.registerFont.side_effect = TTFError("Invalid TTF data")

    # Dummy data stream
    dummy_ttf_stream = b"broken_ttf_data"
    font_name = "BrokenFont"

    # Call the method under test
    result = Font.register_font(font_name, dummy_ttf_stream)

    # Assertions
    assert result is False
    
    # Check that the registration attempt was made
    MockPdfMetrics.registerFont.assert_called_once()


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_empty_stream(MockTTFont, MockPdfMetrics):
    """
    Tests behavior with an empty byte stream. 
    (This usually results in a TTFError, but we test the flow path).
    """
    
    # We expect an empty stream to cause a registration failure
    MockPdfMetrics.registerFont.side_effect = TTFError("Stream was empty")
    
    dummy_ttf_stream = b""
    font_name = "EmptyFont"

    # Call the method under test
    result = Font.register_font(font_name, dummy_ttf_stream)

    # Assertions
    assert result is False
    MockPdfMetrics.registerFont.assert_called_once()
