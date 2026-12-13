import pytest
from unittest.mock import patch
from PyPDFForm.core.font import Font

# We need to mock pdfmetrics because the Font class relies on it internally
# and we do not want to depend on a live ReportLab installation for a unit test.
# We will assume pdfmetrics is imported/available where Font is defined.

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_registered(mock_pdfmetrics):
    """Tests that is_registered returns True when pdfmetrics.getFont succeeds."""
    # Configure the mock to succeed (i.e., not raise an exception)
    mock_pdfmetrics.getFont.return_value = "SomeFontObject"

    # Since is_registered is a static method, we call it directly on the class
    result = Font.is_registered("RegisteredFont")

    assert result is True
    mock_pdfmetrics.getFont.assert_called_once_with("RegisteredFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_not_registered(mock_pdfmetrics):
    """Tests that is_registered returns False when pdfmetrics.getFont raises KeyError."""
    # Configure the mock to raise KeyError, simulating an unregistered font
    mock_pdfmetrics.getFont.side_effect = KeyError

    result = Font.is_registered("UnregisteredFont")

    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("UnregisteredFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_with_empty_name(mock_pdfmetrics):
    """Tests the behavior when an empty string is passed."""
    # An empty string usually won't be a valid font name, so we expect KeyError
    mock_pdfmetrics.getFont.side_effect = KeyError

    result = Font.is_registered("")

    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("")
