import pytest
import os
from io import BytesIO
from unittest.mock import patch, MagicMock
import struct

# Assuming the structure allows direct imports of the components used in the SUT
from PyPDFForm.core.font import Font 

# Define a mock TTFError for controlled testing
class TTFError(Exception):
    """A mock exception used to simulate font file errors."""
    pass

@pytest.fixture
def mock_successful_font_stream():
    """
    Provides a mock byte stream. In a real test scenario, this would be 
    a minimal, valid TTF file. Here, we use random data as a placeholder 
    for testing the success path logic, assuming the underlying mocks handle the complexity.
    """
    return b'\x00\x01\x02\x03' * 10

def test_register_font_success(mock_successful_font_stream):
    """
    Test case where the font registration succeeds.
    """
    font_name = "TestFont"
    
    # We need to mock the TTFont class and pdfmetrics.registerFont
    # to simulate the successful registration process.
    with patch('PyPDFForm.core.font.pdfmetrics.TTFont') as MockTTFont, \
         patch('PyPDFForm.core.font.pdfmetrics.registerFont') as MockRegisterFont:
        
        # Setup MockTTFont to return a dummy object
        mock_ttfont_instance = MockTTFont.return_value
        
        # Execute the function under test
        result = Font.register_font(font_name, mock_successful_font_stream)

        # Assertions
        assert result is True
        
        # Verify TTFont was instantiated correctly
        MockTTFont.assert_called_once()
        
        # Check the arguments passed to TTFont
        args, kwargs = MockTTFont.call_args
        assert args[0] == font_name
        assert kwargs['filename'] is not None
        
        # Verify registerFont was called
        MockRegisterFont.assert_called_once_with(mock_ttfont_instance)


def test_register_font_failure_ttffileerror(mock_successful_font_stream):
    """
    Test case where the font registration fails due to a TTF internal error.
    """
    font_name = "BadFont"

    # We must ensure the failure happens *after* TTFont is instantiated, 
    # during the call to registerFont.
    with patch('PyPDFForm.core.font.pdfmetrics.TTFont') as MockTTFont, \
         patch('PyPDFForm.core.font.pdfmetrics.registerFont') as MockRegisterFont:
        
        # Make the mock registration function raise our simulated TTFError
        MockRegisterFont.side_effect = TTFError("Invalid font structure")
        
        # Execute the function under test
        result = Font.register_font(font_name, mock_successful_font_stream)

        # Assertions
        assert result is False
        
        # Verify TTFont was still attempted
        MockTTFont.assert_called_once()
        
        # Verify registerFont was called
        MockRegisterFont.assert_called_once()


def test_register_font_failure_empty_stream():
    """
    Test case where an empty byte stream is provided. 
    This usually results in a failure during TTFont initialization.
    """
    font_name = "EmptyFont"
    empty_stream = b''

    with patch('PyPDFForm.core.font.pdfmetrics.TTFont') as MockTTFont, \
         patch('PyPDFForm.core.font.pdfmetrics.registerFont') as MockRegisterFont:
        
        # Simulate the failure that would happen when TTFont tries to read an empty file
        MockTTFont.side_effect = TTFError("Cannot read empty file")
        
        # Execute the function under test
        result = Font.register_font(font_name, empty_stream)

        # Assertions
        assert result is False
        
        # Verify TTFont was attempted
        MockTTFont.assert_called_once()
        
        # Verify registerFont was NOT called (since TTFont creation failed first)
        MockRegisterFont.assert_not_called()


def test_register_font_different_font_name():
    """
    Test using a different, complex font name to ensure the wrapper handles the string correctly.
    """
    complex_name = "Cyrillic/Latin-Font_123"
    font_stream = b'\x00\x01\x02'

    with patch('PyPDFForm.core.font.pdfmetrics.TTFont') as MockTTFont, \
         patch('PyPDFForm.core.font.pdfmetrics.registerFont') as MockRegisterFont:
        
        # Setup for success
        MockTTFont.return_value = MagicMock()

        result = Font.register_font(complex_name, font_stream)

        assert result is True
        
        # Verify the font name was passed correctly
        MockTTFont.assert_called_once()
        args, kwargs = MockTTFont.call_args
        assert args[0] == complex_name
        
        # Verify registration happened
        MockRegisterFont.assert_called_once()
