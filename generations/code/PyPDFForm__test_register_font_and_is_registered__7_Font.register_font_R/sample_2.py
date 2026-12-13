import pytest
import os
from io import BytesIO
from unittest.mock import patch, MagicMock

# We need to import the module where Font resides, even if we mock dependencies
# Assuming PyPDFForm.core.font is the correct path
from PyPDFForm.core.font import Font
from reportlab.pdfmetrics import pdfmetrics
# We must also mock the internal classes used by the function
from reportlab.pdfgen.lowlevas import TTFont 
from reportlab.pdfgen.lowlevas import TTFError 

@pytest.fixture
def mock_ttf_stream() -> bytes:
    """Provides a dummy byte stream for testing."""
    return b"This is dummy TTF data."


@patch('PyPDFForm.core.font.TTFont')
@patch('PyPDFForm.core.font.pdfmetrics')
def test_register_font_success(mock_pdfmetrics, MockTTFont, mock_ttf_stream):
    """Tests that register_font returns True when registration succeeds."""
    font_name = "TestFont"

    # Configure the mock to simulate successful registration
    mock_pdfmetrics.registerFont.return_value = None
    
    # Execute the function
    result = Font.register_font(font_name, mock_ttf_stream)

    # Assertions
    assert result is True
    
    # Check that TTFont was initialized correctly
    MockTTFont.assert_called_once()
    call_args, _ = MockTTFont.call_args
    
    # Check font name
    assert call_args[0] == font_name
    
    # Check that pdfmetrics.registerFont was called with the correct TTFont instance
    mock_pdfmetrics.registerFont.assert_called_once()


@patch('PyPDFForm.core.font.TTFont')
@patch('PyPDFForm.core.font.pdfmetrics')
def test_register_font_failure_ttf_error(mock_pdfmetrics, MockTTFont, mock_ttf_stream):
    """Tests that register_font returns False when a TTFError occurs."""
    font_name = "BadFont"

    # Configure the mock to raise TTFError during registration
    mock_pdfmetrics.registerFont.side_effect = TTFError("Invalid font data")

    # Execute the function
    result = Font.register_font(font_name, mock_ttf_stream)

    # Assertions
    assert result is False
    
    # Ensure the registration attempt was made
    mock_pdfmetrics.registerFont.assert_called_once()


def test_register_font_input_types(mock_ttf_stream):
    """
    Tests how the function handles non-byte streams (though Python typing
    should enforce this, we test the internal stream handling).
    
    Note: This test is difficult to write without making the function rely on
    external type checkers. We focus on the core logic: stream creation and usage.
    """
    font_name = "TestFont"

    # Case 1: Input is None (This should ideally fail before the function body, 
    # but we test if the internal mechanism handles the bytes conversion if it somehow gets through)
    with pytest.raises(TypeError):
        # The BytesIO creation will likely fail if the input type is wrong, 
        # or the function might fail later in TTFont initialization.
        Font.register_font(font_name, None)

    # Case 2: Input is a string instead of bytes
    with pytest.raises(TypeError):
        Font.register_font(font_name, "not bytes")

    # Case 3: Successful execution with valid types (covered by the success test, but re-asserting flow)
    # We rely on the success test to confirm the successful path, but this ensures the basic usage is valid.
    try:
        result = Font.register_font(font_name, mock_ttf_stream)
        assert result is True
    except Exception as e:
        pytest.fail(f"Unexpected exception during valid execution path: {e}")
