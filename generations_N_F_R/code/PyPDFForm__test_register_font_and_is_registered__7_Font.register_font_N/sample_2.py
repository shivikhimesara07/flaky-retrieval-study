import pytest
from unittest.mock import MagicMock, patch
import io

# Assuming the structure requires these imports based on the provided function signature
# We must mock the external dependencies (reportlab's internals)
# The actual implementation of Font is assumed to be in PyPDFForm/core/font.py
from PyPDFForm.core.font import Font 

# Define a mock for the internal reportlab mechanisms
# These mocks will be set up using @patch decorators
mock_pdfmetrics = MagicMock()
mock_TTFont = MagicMock()
mock_TTFError = Exception("Mocked TTF Error") # We use a generic Exception for the mock

# Helper function to simulate the class structure for testing isolation
# In a real project, we would import the actual classes, but here we ensure the mocks are available.
# Since Font uses TTFont and pdfmetrics, we need to patch them where they are used.

@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_success(mock_TTFont_class, mock_pdfmetrics):
    """Test that Font.register_font returns True when TTFont registration succeeds."""
    font_name = "TestFont"
    # Create dummy TTF stream (must be non-empty bytes)
    valid_ttf_stream = b'\x00\x01\x02' 

    # Setup the mock TTFont instance creation
    # When TTFont(name=..., filename=...) is called, it returns a mock object.
    mock_ttfont_instance = mock_TTFont_class.return_value
    
    # The registration must succeed (i.e., no exception is raised)
    
    result = Font.register_font(font_name, valid_ttf_stream)

    # Assertions
    assert result is True
    
    # Check if TTFont was initialized correctly
    mock_TTFont_class.assert_called_once()
    
    # Check if pdfmetrics.registerFont was called with the correct instance
    mock_pdfmetrics.registerFont.assert_called_once_with(mock_ttfont_instance)


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_ttf_error(mock_TTFont_class, mock_pdfmetrics):
    """Test that Font.register_font returns False when TTFError is raised."""
    font_name = "BadFont"
    # Create dummy TTF stream
    invalid_ttf_stream = b'some garbage data'

    # Force the TTFont creation to raise the specific error
    mock_TTFont_class.side_effect = mock_TTFError

    # Use a local patch for TTFError to ensure the exception type matches the code logic
    with patch('PyPDFForm.core.font.TTFError', mock_TTFError):
        result = Font.register_font(font_name, invalid_ttf_stream)

    # Assertions
    assert result is False
    
    # Check that TTFont was attempted to be initialized
    mock_TTFont_class.assert_called_once()
    
    # Check that pdfmetrics.registerFont was NOT called (because the error occurred during initialization)
    mock_pdfmetrics.registerFont.assert_not_called()


def test_register_font_io_cleanup(mocker):
    """Test that the BytesIO object is properly closed even if registration fails."""
    font_name = "CleanupTest"
    valid_ttf_stream = b'\x00\x01\x02'

    # Mock TTFont to raise an error
    mocker.patch('PyPDFForm.core.font.TTFont', side_effect=mock_TTFError)
    
    # Mock the internal BytesIO object creation and behavior
    mock_bytes_io = MagicMock(spec=io.BytesIO)
    mock_bytes_io.write.return_value = None
    mock_bytes_io.seek.return_value = 0
    
    # We need to patch BytesIO specifically where it is used in Font.register_font
    with patch('PyPDFForm.core.font.BytesIO', return_value=mock_bytes_io):
        result = Font.register_font(font_name, valid_ttf_stream)

    # Assert that the resource cleanup method (close) was called
    mock_bytes_io.close.assert_called_once()
    assert result is False
