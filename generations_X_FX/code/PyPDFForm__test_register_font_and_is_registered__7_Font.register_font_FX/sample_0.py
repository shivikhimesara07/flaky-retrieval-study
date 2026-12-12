import os
import pytest
from unittest.mock import patch, MagicMock
from io import BytesIO

# Assuming the necessary internal imports are available for context
# We need to mock external dependencies (pdfmetrics, TTFont, TTFError)
# Since the actual implementation uses these, we must mock them out for a pure unit test.
# We will define simple mock classes/objects to simulate the environment.

# Mock necessary components from reportlab/pdfmetrics
class TTFError(Exception):
    pass

class MockTTFont:
    def __init__(self, name, filename):
        pass

class MockPDFMetrics:
    @staticmethod
    def registerFont(font):
        # This mock will be replaced by patch in actual tests
        pass

# Patch the external dependencies used by Font.register_font
# We'll assume these are imported globally within PyPDFForm/core/font.py
# For the test environment, we mock them where they are accessed.

# Import the class under test
from PyPDFForm.core.font import Font

# --- Fixtures ---

@pytest.fixture(scope="module")
def font_samples():
    """Fixture providing the path to font samples."""
    # Mimics the structure of the original test
    return os.path.join(os.path.dirname(__file__), "..", "..", "font_samples")

@pytest.fixture
def valid_ttf_stream():
    """Fixture providing a valid dummy TTF byte stream."""
    # In a real scenario, this would be read from a font file.
    # For mocking success, a small non-zero byte stream is sufficient.
    return b'\x00\x01\x02\x03\x04'

@pytest.fixture
def invalid_ttf_stream():
    """Fixture providing an invalid dummy TTF byte stream."""
    return b'\xff\xff\xff\xff'

# --- Tests ---

@patch('PyPDFForm.core.font.pdfmetrics')
def test_register_font_success(mock_pdfmetrics, valid_ttf_stream, font_samples):
    """
    Tests successful font registration.
    Ensures pdfmetrics.registerFont is called and True is returned.
    """
    # Setup the mock to simulate successful registration
    mock_pdfmetrics.registerFont.return_value = None

    # Initialize the Font instance
    font_instance = Font()

    # Simulate reading the font data from the fixture
    # In a real scenario, we would read from the file path provided by font_samples
    # but since we are testing the core logic using a stream, we use the fixture directly.

    result = font_instance.register_font("TestFont", valid_ttf_stream)

    # Assertions
    assert result is True
    mock_pdfmetrics.registerFont.assert_called_once()


@patch('PyPDFForm.core.font.pdfmetrics')
def test_register_font_failure_ttferror(mock_pdfmetrics, invalid_ttf_stream):
    """
    Tests font registration failure due to TTF corruption (TTFError).
    Ensures the exception is caught and False is returned.
    """
    # Setup the mock to raise TTFError upon registration attempt
    mock_pdfmetrics.registerFont.side_effect = TTFError("Invalid TTF format")

    # Initialize the Font instance
    font_instance = Font()

    result = font_instance.register_font("CorruptFont", invalid_ttf_stream)

    # Assertions
    assert result is False
    mock_pdfmetrics.registerFont.assert_called_once()


@patch('PyPDFForm.core.font.pdfmetrics')
def test_register_font_empty_stream(mock_pdfmetrics, font_instance):
    """
    Tests registration attempt with an empty byte stream.
    This often results in a parsing error, which should be caught as TTFError.
    """
    # Setup the mock to raise TTFError when fed an empty stream
    mock_pdfmetrics.registerFont.side_effect = TTFError("Empty stream")

    result = font_instance.register_font("EmptyFont", b'')

    # Assertions
    assert result is False
    mock_pdfmetrics.registerFont.assert_called_once()


# Note: The original tests used file reading for setup. If we wanted to strictly mirror
# the structure provided in the prompt (using the font_samples fixture), we would
# need to integrate mocking for file I/O, but since the function takes `ttf_stream: bytes`,
# using byte streams directly with mocks is the most robust unit testing approach.
