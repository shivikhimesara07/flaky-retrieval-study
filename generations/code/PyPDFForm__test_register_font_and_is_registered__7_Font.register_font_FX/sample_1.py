import pytest
from unittest.mock import patch, MagicMock
from io import BytesIO

# Import the class under test
from PyPDFForm.core.font import Font

# Define mock classes/modules needed by the function
class MockTTFError(Exception):
    pass

class MockTTFont:
    def __init__(self, name, filename):
        pass

# We need to patch the external dependencies used inside Font.register_font
# These dependencies are likely imported within PyPDFForm/core/font.py itself,
# so we patch them where they are used (or where the Font class is defined).

@pytest.fixture
def dummy_ttf_stream():
    """Provides a dummy byte stream for testing."""
    return b"fake ttf content"

@patch("PyPDFForm.core.font.TTFont", new=MockTTFont)
@patch("PyPDFForm.core.font.pdfmetrics")
def test_register_font_success(mock_pdfmetrics, dummy_ttf_stream):
    """Tests that registration succeeds and returns True when the font is valid."""
    
    # Setup: Ensure registerFont does not raise an exception
    mock_pdfmetrics.registerFont.return_value = None
    
    # Act
    result = Font.register_font("TestFont", dummy_ttf_stream)
    
    # Assert
    assert result is True
    
    # Verify that registerFont was called exactly once
    mock_pdfmetrics.registerFont.assert_called_once()
    
    # Verify the input to registerFont (checking TTFont initialization)
    call_args, call_kwargs = mock_pdfmetrics.registerFont.call_args
    
    # The first argument is the TTFont instance
    ttf_instance = call_args[0]
    
    # Check the font name
    assert ttf_instance.name == "TestFont"
    
    # Check that a BytesIO object was passed as the filename/buffer
    # We expect the filename parameter to be the BytesIO object itself
    assert isinstance(ttf_instance.filename, BytesIO)


@patch("PyPDFForm.core.font.TTFont", new=MockTTFont)
@patch("PyPDFForm.core.font.pdfmetrics")
def test_register_font_failure_due_to_ttf_error(mock_pdfmetrics, dummy_ttf_stream):
    """Tests that registration fails and returns False when TTFError occurs."""
    
    # Setup: Force registerFont to raise the specific TTFError
    mock_pdfmetrics.registerFont.side_effect = MockTTFError
    
    # Act
    result = Font.register_font("BadFont", dummy_ttf_stream)
    
    # Assert
    assert result is False
    
    # Verify that registerFont was still attempted
    mock_pdfmetrics.registerFont.assert_called_once()


@patch("PyPDFForm.core.font.TTFont", new=MockTTFont)
@patch("PyPDFForm.core.font.pdfmetrics")
def test_register_font_stream_handling(mock_pdfmetrics, dummy_ttf_stream):
    """Tests that the input stream is correctly wrapped and reset for reading."""
    
    mock_pdfmetrics.registerFont.return_value = None
    
    # Act
    Font.register_font("StreamTest", dummy_ttf_stream)
    
    # Assert
    mock_pdfmetrics.registerFont.assert_called_once()
    
    # Check the internal mechanism: The argument passed to registerFont should be a BytesIO object
    call_args, _ = mock_pdfmetrics.registerFont.call_args
    ttf_instance = call_args[0]
    
    # Check if the filename attribute is a BytesIO instance
    assert isinstance(ttf_instance.filename, BytesIO)
