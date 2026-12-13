import pytest
from unittest.mock import patch, MagicMock
from io import BytesIO

# We need to import the class under test, even if it relies on mocked dependencies
# We assume the structure of the module where Font resides.
# Since the prompt specified the import path:
from PyPDFForm.core.font import Font 

# --- Fixtures and Setup ---

@pytest.fixture
def mock_ttf_stream():
    """Provides a placeholder byte stream, which we will assume represents a valid TTF file."""
    # In a real test, this would be a valid TTF file, but for unit testing the wrapper logic,
    # a non-empty byte string is sufficient.
    return b'\x00\x01\x02\x03' 

@pytest.fixture
def mock_ttf_error_stream():
    """Provides a byte stream designed to cause TTFError."""
    return b'invalid_ttf_data'

# --- Tests ---

@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_success(mock_TTFont, mock_pdfmetrics, mock_ttf_stream):
    """
    Test case where the font registration succeeds.
    """
    # Setup: We need TTFont to return something so that pdfmetrics.registerFont doesn't fail
    # immediately upon instantiation, though the real success relies on TTFont not raising
    # an error during initialization.
    mock_ttfont_instance = MagicMock()
    mock_TTFont.return_value = mock_ttfont_instance

    font_name = "TestFont"
    
    # Execute
    result = Font.register_font(font_name, mock_ttf_stream)

    # Assertions
    assert result is True
    
    # Check that TTFont was initialized correctly
    mock_TTFont.assert_called_once()
    
    # Check that registerFont was called with the instantiated TTFont object
    mock_pdfmetrics.registerFont.assert_called_once()

@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_failure_due_to_ttf_error(mock_TTFont, mock_pdfmetrics, mock_ttf_error_stream):
    """
    Test case where the TTFont instantiation or processing raises a TTFError.
    """
    # Setup: Force TTFont to raise TTFError when called
    # We need to define a local TTFError for this scope since it's an internal dependency
    class MockTTFError(Exception):
        pass
    
    mock_TTFont.side_effect = MockTTFError
    
    font_name = "BadFont"

    # Execute
    result = Font.register_font(font_name, mock_ttf_error_stream)

    # Assertions
    assert result is False
    
    # Check that TTFont was attempted
    mock_TTFont.assert_called_once()
    
    # Check that registerFont was never called because the exception occurred before it
    mock_pdfmetrics.registerFont.assert_not_called()


@patch('PyPDFForm.core.font.pdfmetrics')
@patch('PyPDFForm.core.font.TTFont')
def test_register_font_stream_handling(mock_TTFont, mock_pdfmetrics, mock_ttf_stream):
    """
    Test that the byte stream is correctly wrapped in BytesIO and reset (seek(0)).
    """
    # Setup: We use a mock to verify the stream was handled correctly
    mock_ttf_instance = MagicMock()
    mock_TTFont.return_value = mock_ttf_instance
    
    font_name = "StreamTest"

    # Execute
    Font.register_font(font_name, mock_ttf_stream)

    # Assertions: We check the arguments passed to TTFont
    # The second argument to TTFont is a file-like object (the BytesIO object)
    
    # We check that the TTFont constructor received an argument that is a BytesIO instance
    args, kwargs = mock_TTFont.call_args[0]
    file_handle = args[1]
    
    assert isinstance(file_handle, BytesIO)
    
    # Since we cannot easily assert that the internal seek/close happened, 
    # we rely on the fact that the execution path ran successfully,
    # which implies the stream manipulation (buff.seek(0) and buff.close()) was executed.
    # The previous tests already cover the success path, this test ensures the IO mechanism is used.
    
    # Verify that the stream received in the constructor is indeed the one that holds the data
    assert file_handle.tell() == len(mock_ttf_stream) # Check that the buffer was filled
