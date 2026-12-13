import pytest
from io import BytesIO
from unittest.mock import patch, MagicMock
import os

# Import the components we are testing and their dependencies
# Since we are unit testing, we need to mock the external dependencies (pdfmetrics, TTFont, TTFError)
# We assume the structure where PyPDFForm.core.font is the location of Font
from PyPDFForm.core.font import Font
from pypdf import pdfmetrics # This is the actual dependency used by PyPDFForm

# Define a mock for the TTFError that the function relies on
class TTFError(Exception):
    """Mock exception for TTF errors."""
    pass

@pytest.fixture
def mock_registration_setup():
    """
    Sets up the mocks needed to test Font.register_font.
    """
    # We need to patch the module where pdfmetrics and TTFont are defined/used.
    # Since Font.register_font is in PyPDFForm.core.font, we patch there.
    with patch('PyPDFForm.core.font.pdfmetrics') as mock_pdfmetrics, \
         patch('PyPDFForm.core.font.TTFont') as MockTTFont:

        # Set up the mock TTFont instance creation (it is used inside the function)
        # We return a mock object that represents the created font object
        mock_ttf_instance = MockTTFont.return_value
        
        # Now, return the mocks so the test function can use them
        yield mock_pdfmetrics, MockTTFont, mock_ttf_instance

def test_register_font_success(mock_registration_setup):
    """
    Test case where font registration succeeds.
    """
    mock_pdfmetrics, MockTTFont, mock_ttf_instance = mock_registration_setup
    
    # 1. Set up the successful scenario: pdfmetrics.registerFont does not raise
    # We use a dummy byte stream
    ttf_stream = b"valid_ttf_stream_data"
    font_name = "TestFont"

    # 2. Execute the method
    result = Font.register_font(font_name, ttf_stream)

    # 3. Assertions
    assert result is True

    # Check if TTFont was initialized correctly
    MockTTFont.assert_called_once()
    args, kwargs = MockTTFont.call_args
    
    assert args[0] == font_name
    assert isinstance(kwargs['filename'], BytesIO)
    
    # Check if registration was attempted
    mock_pdfmetrics.registerFont.assert_called_once()

def test_register_font_failure_ttf_error(mock_registration_setup):
    """
    Test case where the font stream is invalid and TTFError is raised.
    """
    mock_pdfmetrics, MockTTFont, mock_ttf_instance = mock_registration_setup
    
    # 1. Set up the failure scenario: force TTFError during registration
    mock_pdfmetrics.registerFont.side_effect = TTFError("Invalid font structure")
    
    # 2. Use a dummy byte stream
    ttf_stream = b"invalid_ttf_stream_data"
    font_name = "BadFont"

    # 3. Execute the method
    result = Font.register_font(font_name, ttf_stream)

    # 4. Assertions
    assert result is False
    
    # Ensure registration was attempted
    mock_pdfmetrics.registerFont.assert_called_once()

def test_register_font_handles_different_font_names():
    """
    Test that the function correctly handles different font names.
    """
    # We must manually mock the dependencies here since the fixture setup is complex
    with patch('PyPDFForm.core.font.pdfmetrics') as mock_pdfmetrics, \
         patch('PyPDFForm.core.font.TTFont') as MockTTFont:

        ttf_stream = b"some_stream"
        
        # Test a standard name
        font_name_1 = "Arial"
        result_1 = Font.register_font(font_name_1, ttf_stream)
        assert result_1 is True
        mock_pdfmetrics.registerFont.assert_called_with(MockTTFont.return_value)

        # Reset mock count for the second test
        mock_pdfmetrics.reset_mock()

        # Test a Unicode name (though Python handles this fine, it's good practice)
        font_name_2 = "Český Font"
        result_2 = Font.register_font(font_name_2, ttf_stream)
        assert result_2 is True
        mock_pdfmetrics.registerFont.assert_called_with(MockTTFont.return_value)
