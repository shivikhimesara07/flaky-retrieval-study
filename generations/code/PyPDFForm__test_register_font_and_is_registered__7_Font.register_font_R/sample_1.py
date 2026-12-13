import pytest
from io import BytesIO
from unittest.mock import patch, MagicMock
from PyPDFForm.core.font import Font
from reportlab.pdfbase.ttfonts import TTFError # We need to mock this specific exception

@pytest.fixture
def mock_ttf_stream():
    """Provides a stream of dummy bytes suitable for registration tests."""
    # A minimal, non-functional byte stream is sufficient for testing the logic flow
    return b'\x00\x01\x02\x03'

def test_register_font_success(mock_ttf_stream):
    """
    Tests that register_font returns True when the underlying TTFont registration succeeds.
    """
    # Patch the external ReportLab dependency (pdfmetrics.registerFont)
    with patch('PyPDFForm.core.font.pdfmetrics.registerFont') as mock_register:
        # The mock should succeed, meaning no exception is raised
        result = Font.register_font("TestFont", mock_ttf_stream)

        # Assertions
        assert result is True
        # Ensure the registration method was called exactly once
        mock_register.assert_called_once()

def test_register_font_failure_ttf_error(mock_ttf_stream):
    """
    Tests that register_font returns False when the underlying TTFont registration fails
    (i.e., TTFError is raised).
    """
    # Patch the external ReportLab dependency (pdfmetrics.registerFont)
    with patch('PyPDFForm.core.font.pdfmetrics.registerFont') as mock_register:
        # Configure the mock to raise the specific TTFError
        mock_register.side_effect = TTFError("Invalid font structure")

        result = Font.register_font("BadFont", mock_ttf_stream)

        # Assertions
        assert result is False
        mock_register.assert_called_once()

def test_register_font_empty_stream_failure():
    """
    Tests that providing an empty byte stream results in failure (TTFError).
    """
    empty_stream = b''

    # Patch the external ReportLab dependency (pdfmetrics.registerFont)
    with patch('PyPDFForm.core.font.pdfmetrics.registerFont') as mock_register:
        # We assume that an empty stream will cause TTFError
        mock_register.side_effect = TTFError("Cannot register empty font")

        result = Font.register_font("EmptyFont", empty_stream)

        # Assertions
        assert result is False
        mock_register.assert_called_once()

def test_register_font_different_font_name():
    """
    Ensures that the font name is correctly passed to the TTFont constructor.
    """
    font_name = "MyCustomAwesomeFont"
    mock_ttf_stream = b'\x00\x01\x02\x03'

    # We need to patch TTFont constructor to inspect arguments
    with patch('PyPDFForm.core.font.TTFont') as MockTTFont:
        # Ensure the mock TTFont object successfully registers (no exception)
        with patch('PyPDFForm.core.font.pdfmetrics.registerFont') as mock_register:
            # Set up the mock TTFont instance to prevent the internal registration logic from failing
            mock_ttfont_instance = MockTTFont.return_value
            mock_ttfont_instance.filename = BytesIO() # Simulate the file handle

            result = Font.register_font(font_name, mock_ttf_stream)

            assert result is True
            
            # Check that TTFont was called with the correct name and a BytesIO object
            MockTTFont.assert_called_once()
            
            # Check the arguments passed to TTFont
            called_args, _ = MockTTFont.call_args
            
            # The first argument should be the name
            assert called_args[0] == font_name
            
            # The second argument (filename) must be a BytesIO object
            assert isinstance(called_args[1], BytesIO)
