import pytest
from unittest.mock import MagicMock, patch
from io import BytesIO

# Assuming PyPDFForm imports structure, we need to import the Font class
# and simulate the necessary dependencies it relies on (pypdf components).
# Since the provided snippet shows Font being imported, we'll assume
# that the necessary dependencies (like TTFont, pdfmetrics, TTFError)
# are available or accessible via patching.

# Mock the external dependencies used by the Font class implementation
# We need to mock the components that are likely imported internally by Font.
# For this test, we'll mock the module where these dependencies reside.

# We redefine the Font class here for context, but in a real test setup,
# we would import the actual Font class and patch its dependencies.
# Since we cannot rely on the full environment setup, we rely on patching
# the external modules that the Font class uses internally.

# Mocking the dependencies (TTFont, pdfmetrics, TTFError)
# We assume these come from a library like pypdf.
MockTTFError = Exception("TTF Error") # A simple replacement for the actual exception
MockTTFont = MagicMock()

# Use a specific patch target that covers where the Font class accesses these
# (e.g., if Font uses `from pypdf import pdfmetrics, TTFont, TTFError`)
# We patch the function that Font calls: pdfmetrics.registerFont
@patch('PyPDFForm.core.font.TTFont', new=MockTTFont)
@patch('PyPDFForm.core.font.pdfmetrics')
def test_register_font_success(mock_pdfmetrics, Font):
    """Tests successful font registration."""
    
    # Setup the mock
    mock_pdfmetrics.registerFont.return_value = None

    font_name = "TestFont"
    ttf_stream = b"\x00\x01\x02"

    # Instantiate the Font class (assuming it's importable)
    font_instance = Font()

    # Execute the function under test
    result = font_instance.register_font(font_name, ttf_stream)

    # Assertions
    assert result is True

    # Verify that the registration function was called exactly once
    mock_pdfmetrics.registerFont.assert_called_once()

    # Verify that TTFont was initialized correctly and passed to registerFont
    # The argument passed to registerFont is TTFont(name=font_name, filename=buff)
    call_args = mock_pdfmetrics.registerFont.call_args[0][0]
    assert call_args.name == font_name
    # Note: The filename argument points to the BytesIO buffer, which is handled internally.

@patch('PyPDFForm.core.font.TTFont', new=MockTTFont)
@patch('PyPDFForm.core.font.pdfmetrics')
def test_register_font_failure_on_ttf_error(mock_pdfmetrics, Font):
    """Tests failure when TTFont raises a TTFError."""
    
    # Setup the mock to raise TTFError when registerFont is called
    mock_pdfmetrics.registerFont.side_effect = MockTTFError

    font_name = "BadFont"
    ttf_stream = b"invalid data"

    # Instantiate the Font class
    font_instance = Font()

    # Execute the function under test
    result = font_instance.register_font(font_name, ttf_stream)

    # Assertions
    assert result is False
    mock_pdfmetrics.registerFont.assert_called_once()

@patch('PyPDFForm.core.font.TTFont', new=MockTTFont)
@patch('PyPDFForm.core.font.pdfmetrics')
def test_register_font_handles_empty_stream(mock_pdfmetrics, Font):
    """Tests behavior when an empty font stream is provided."""
    
    # Setup the mock for success
    mock_pdfmetrics.registerFont.return_value = None

    font_name = "EmptyFont"
    ttf_stream = b"" # Empty bytes

    # Instantiate the Font class
    font_instance = Font()

    # Execute the function under test
    result = font_instance.register_font(font_name, ttf_stream)

    # Assertions
    assert result is True
    mock_pdfmetrics.registerFont.assert_called_once()
