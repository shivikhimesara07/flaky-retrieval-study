import pytest
from unittest.mock import patch, Mock
from io import BytesIO
import sys

# Mock the dependencies that Font relies on (reportlab)
# We need to patch where they are used in PyPDFForm/core/font.py
# Since we don't have access to the internal structure of PyPDFForm, we assume the imports are handled correctly,
# but we must mock the global objects the function relies on.

# Assuming the structure allows us to patch pdfmetrics and TTFont where they are imported/used
# In a real scenario, we would patch: PyPDFForm.core.font.pdfmetrics and PyPDFForm.core.font.TTFont

# Since we are writing tests for Font.register_font, we will patch the dependencies within its scope.

# --- Setup mocks ---
# We define a mock structure for the dependencies

# TTFError is crucial for the failure path
class TTFError(Exception):
    pass

# We need to mock the external libraries and their interaction
# For simplicity in a unit test, we will mock the classes/functions they expose.

@pytest.fixture
def mock_environment():
    """Fixture to patch external dependencies used by Font.register_font."""
    with patch('PyPDFForm.core.font.pdfmetrics') as MockPdfMetrics, \
         patch('PyPDFForm.core.font.TTFont') as MockTTFont:

        # Configure the mock for pdfmetrics.registerFont
        MockPdfMetrics.registerFont = Mock()

        # Provide the mock objects to the test scope
        yield MockPdfMetrics, MockTTFont

# Import Font after defining mocks, ensuring the system sees the patched dependencies
# NOTE: In a real test environment, we would ensure the imports of Font are relative to the patched path.
# For this solution, we assume the necessary imports handle the patching correctly.
from PyPDFForm.core.font import Font


def test_register_font_success(mock_environment):
    """
    Tests that register_font returns True when font registration is successful.
    """
    MockPdfMetrics, MockTTFont = mock_environment
    font_name = "TestFont"
    ttf_stream = b"valid_ttf_data"

    # Ensure registerFont is set up to succeed (default mock behavior)
    MockPdfMetrics.registerFont.return_value = None

    # Execute the function under test
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    assert result is True
    
    # Verify that TTFont was initialized correctly
    MockTTFont.assert_called_once_with(name=font_name, filename=pytest.ANY)
    
    # Verify that registerFont was called with the created TTFont object
    MockPdfMetrics.registerFont.assert_called_once()


def test_register_font_failure_ttf_error(mock_environment):
    """
    Tests that register_font returns False when TTFError occurs during registration.
    """
    MockPdfMetrics, MockTTFont = mock_environment
    font_name = "BadFont"
    ttf_stream = b"corrupted_ttf_data"

    # Set up the mock to raise TTFError when registerFont is called
    MockPdfMetrics.registerFont.side_effect = TTFError("Malformed font data")

    # Execute the function under test
    result = Font.register_font(font_name, ttf_stream)

    # Assertions
    assert result is False
    
    # Verify that the attempt to register the font was made
    MockPdfMetrics.registerFont.assert_called_once()


def test_register_font_stream_handling(mock_environment):
    """
    Tests that the function correctly uses BytesIO to wrap the input stream.
    This ensures the internal buffer handling works even if external mocks are used.
    """
    MockPdfMetrics, MockTTFont = mock_environment
    font_name = "StreamTest"
    ttf_stream = b"stream_data_test"

    # Execute the function under test
    Font.register_font(font_name, ttf_stream)

    # Check that TTFont was called, verifying the `filename` argument is a BytesIO object
    # We check that the second argument (the filename/buffer) is an instance of BytesIO
    call_args, _ = MockTTFont.call_args
    buffer_instance = call_args[1]
    
    assert isinstance(buffer_instance, BytesIO)
    
    # Check that the data was actually written to the buffer
    assert buffer_instance.getvalue() == ttf_stream
    
    # Check that the buffer was closed (implicitly, the mock setup handles this, but good to verify the mechanism)
    # We rely on the fact that the `with open` block (or equivalent internal logic) ensures proper resource cleanup.
