import pytest
from unittest.mock import patch, MagicMock
from io import BytesIO

# Import the function under test
from PyPDFForm.core.font import Font

# Mock external dependencies used by the function:
# TTFont, pdfmetrics, and TTFError
class MockTTFError(Exception):
    """A mock exception to simulate TTF loading errors."""
    pass

# Define a standard dummy font stream for successful tests
DUMMY_TTF_STREAM = b"fake_ttf_data"

@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_success(MockTTFont, MockPdfMetrics):
    """Tests successful font registration."""
    
    # Setup mocks for success
    # MockTTFont will be instantiated, and its return value (the font object)
    # is what pdfmetrics.registerFont expects.
    mock_font_instance = MockTTFont.return_value
    
    # Ensure registerFont does nothing and returns None (or True implicitly)
    MockPdfMetrics.registerFont.return_value = None

    # Execute the function under test
    result = Font.register_font("TestFont", DUMMY_TTF_STREAM)

    # Assertions
    assert result is True
    
    # 1. Check if TTFont was initialized correctly with the name and stream
    MockTTFont.assert_called_once()
    args, kwargs = MockTTFont.call_args
    assert kwargs['name'] == "TestFont"
    # Check that the stream passed to TTFont is the content of the BytesIO buffer
    assert kwargs['filename'].read() == DUMMY_TTF_STREAM
    
    # 2. Check if registerFont was called with the initialized font object
    MockPdfMetrics.registerFont.assert_called_once_with(mock_font_instance)


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_failure_ttf_error(MockTTFont, MockPdfMetrics):
    """Tests font registration failure when TTFError occurs."""
    
    # Setup mocks for failure: make TTFont initialization raise TTFError
    MockTTFont.side_effect = MockTTFError

    # Execute the function under test
    result = Font.register_font("BadFont", DUMMY_TTF_STREAM)

    # Assertions
    assert result is False
    
    # Verify that TTFont was still attempted
    MockTTFont.assert_called_once()
    
    # Verify that registerFont was never called (because TTFont failed first)
    MockPdfMetrics.registerFont.assert_not_called()

@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_empty_stream(MockTTFont, MockPdfMetrics):
    """Tests behavior when an empty font stream is provided."""
    
    # An empty stream should typically fail the TTFont initialization
    MockTTFError = MockTTFError
    MockTTFont.side_effect = MockTTFError
    
    empty_stream = b""
    
    result = Font.register_font("EmptyFont", empty_stream)

    # Assertions
    assert result is False
    MockTTFont.assert_called_once()
    MockPdfMetrics.registerFont.assert_not_called()
