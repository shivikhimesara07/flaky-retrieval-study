import pytest
from unittest.mock import patch
from PyPDFForm.core.font import Font

# Define a placeholder for pdfmetrics since it's an external dependency
# and we need to mock its behavior.
# In a real environment, this might be where ReportLab's pdfmetrics comes from.
class MockPDFMetrics:
    def getFont(self, font_name: str):
        # This method will be mocked
        pass

# Patch the global dependency (assuming pdfmetrics is available in the module scope
# where Font is defined or imported from)
@patch('PyPDFForm.core.font.pdfmetrics', MockPDFMetrics())
def test_is_registered_when_font_is_registered():
    """Tests that is_registered returns True if the font is known to pdfmetrics."""
    # Configure the mock getFont to succeed (i.e., not raise KeyError)
    # We use a side_effect that does nothing, simulating a successful call.
    with patch('PyPDFForm.core.font.pdfmetrics.getFont') as mock_getFont:
        mock_getFont.return_value = None  # Simulate success
        
        # Call the method under test
        result = Font.is_registered("KnownFont")
        
        # Assertions
        assert result is True
        mock_getFont.assert_called_once_with("KnownFont")

@patch('PyPDFForm.core.font.pdfmetrics', MockPDFMetrics())
def test_is_registered_when_font_is_not_registered():
    """Tests that is_registered returns False if the font raises KeyError."""
    # Configure the mock getFont to raise KeyError
    with patch('PyPDFForm.core.font.pdfmetrics.getFont') as mock_getFont:
        mock_getFont.side_effect = KeyError("Font not found")
        
        # Call the method under test
        result = Font.is_registered("UnknownFont")
        
        # Assertions
        assert result is False
        mock_getFont.assert_called_once_with("UnknownFont")

@patch('PyPDFForm.core.font.pdfmetrics', MockPDFMetrics())
def test_is_registered_with_empty_string():
    """Tests behavior when an empty string is passed as font_name."""
    # An empty string usually won't be registered, so we expect KeyError
    with patch('PyPDFForm.core.font.pdfmetrics.getFont') as mock_getFont:
        mock_getFont.side_effect = KeyError("Cannot find empty font name")
        
        result = Font.is_registered("")
        
        assert result is False
        mock_getFont.assert_called_once_with("")
