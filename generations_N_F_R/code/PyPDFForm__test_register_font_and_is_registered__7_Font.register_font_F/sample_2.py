import pytest
import io
from unittest.mock import patch, MagicMock
from PyPDFForm.core.font import Font

# We need to mock the external dependencies used by Font.register_font
# These are typically provided by ReportLab's internals.
# We will use patch decorators to control the behavior of TTFont and pdfmetrics.

@pytest.fixture
def mock_ttf_stream():
    """A valid byte stream simulation."""
    return b'\x00\x01\x02\x03'

@patch('PyPDFForm.core.font.TTFError', Exception)
@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_success(mock_TTFont, mock_pdfmetrics, mock_ttf_error, mock_ttf_stream):
    """Test that register_font returns True when successful."""
    
    # Setup: Ensure registerFont does not raise an error
    mock_pdfmetrics.registerFont.return_value = None

    font_name = "TestFont"
    ttf_stream = mock_ttf_stream
    
    # Execution
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    assert result is True
    
    # Verify the process steps:
    # 1. The stream was written and sought
    assert isinstance(mock_TTFont.return_value.filename, io.BytesIO)
    
    # 2. TTFont was instantiated with the correct name and stream
    mock_TTFont.assert_called_once()
    args, _ = mock_TTFont.call_args
    assert args[0] == font_name
    
    # 3. pdfmetrics.registerFont was called
    mock_pdfmetrics.registerFont.assert_called_once()

@patch('PyPDFForm.core.font.TTFError', Exception)
@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_failure_due_to_ttf_error(mock_TTFont, mock_pdfmetrics, mock_ttf_error, mock_ttf_stream):
    """Test that register_font returns False when TTFError is raised."""
    
    # Setup: Make TTFont construction (or subsequent operations) raise the defined TTFError
    mock_ttf_error.side_effect = Exception("Invalid font structure")

    font_name = "BadFont"
    ttf_stream = mock_ttf_stream

    # Execution
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    assert result is False
    
    # Verify that the process still attempted to register and failed gracefully
    mock_pdfmetrics.registerFont.assert_called_once()


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_empty_stream_behavior(mock_TTFont, mock_pdfmetrics):
    """Test behavior when an empty byte stream is provided."""
    
    font_name = "EmptyFont"
    ttf_stream = b"" # Empty stream
    
    # Execution
    # This test verifies that the function handles the byte stream flow correctly,
    # even if the underlying PDF generation system might fail later.
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    # Since the implementation does not explicitly check stream size, it relies on 
    # TTFont and pdfmetrics to raise an error if the stream is truly invalid.
    # For a pure unit test, we expect success unless an error is mocked.
    # Given the provided implementation structure (no try/except for stream size),
    # we assume it attempts registration and should return True unless a TTFError occurs.
    assert result is True

@patch('PyPDFForm.core.font.TTFError', Exception)
@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_stream_is_not_bytes(mock_TTFont, mock_pdfmetrics, mock_ttf_error):
    """
    Test case where the input stream is not bytes (e.g., a string). 
    Python's byte stream logic should handle this by raising an error internally 
    when trying to write, which will then be caught by the TTFError logic 
    if the underlying ReportLab component raises it.
    """
    
    # Setup: Force a TTFError to simulate the failure caused by incorrect input type
    mock_ttf_error.side_effect = Exception("Incorrect stream type")

    font_name = "WrongTypeFont"
    # Provide a string instead of bytes
    ttf_stream = "some string" 

    # Execution
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    assert result is False
