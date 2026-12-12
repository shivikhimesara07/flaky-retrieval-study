import pytest
from unittest.mock import patch
from PyPDFForm.core.font import Font

# We need to patch the pdfmetrics object used inside Font.is_registered.
# Assuming pdfmetrics is imported at the module level of PyPDFForm.core.font.
# The patch target must be the location where the object is looked up.

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_true_when_font_is_known(mock_pdfmetrics):
    """Tests that is_registered returns True when pdfmetrics successfully finds the font."""
    # Configure the mock to succeed (i.e., not raise KeyError)
    mock_pdfmetrics.getFont.return_value = "dummy_font_object"

    # Since is_registered is a static method, we call it directly on the class
    result = Font.is_registered("KnownFont")

    assert result is True
    mock_pdfmetrics.getFont.assert_called_once_with("KnownFont")


@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_false_when_font_is_unknown(mock_pdfmetrics):
    """Tests that is_registered returns False when pdfmetrics raises KeyError."""
    # Configure the mock to raise KeyError
    mock_pdfmetrics.getFont.side_effect = KeyError

    result = Font.is_registered("UnknownFont")

    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("UnknownFont")


@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_false_on_empty_string(mock_pdfmetrics):
    """Tests behavior when an empty string is passed as font_name."""
    # An empty string will likely not be registered, so we expect KeyError
    mock_pdfmetrics.getFont.side_effect = KeyError

    result = Font.is_registered("")

    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("")
