import pytest
from unittest.mock import patch
from PyPDFForm.core.font import Font

# We need to mock the external dependency pdfmetrics
# Assuming pdfmetrics is imported within PyPDFForm.core.font
# We target where the mock needs to be applied (the module containing the function under test)

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_registered(mock_pdfmetrics):
    """
    Tests that is_registered returns True when pdfmetrics.getFont succeeds.
    """
    # Configure the mock to successfully return something (e.g., a dummy font object)
    mock_pdfmetrics.getFont.return_value = "DummyFontObject"

    # Act
    result = Font.is_registered("KnownFont")

    # Assert
    assert result is True
    mock_pdfmetrics.getFont.assert_called_once_with("KnownFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_not_registered(mock_pdfmetrics):
    """
    Tests that is_registered returns False when pdfmetrics.getFont raises KeyError.
    """
    # Configure the mock to raise KeyError
    mock_pdfmetrics.getFont.side_effect = KeyError

    # Act
    result = Font.is_registered("UnknownFont")

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("UnknownFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_with_empty_string(mock_pdfmetrics):
    """
    Tests behavior when checking an empty font name (should likely fail/not be registered).
    """
    # Configure the mock to fail for an empty string
    mock_pdfmetrics.getFont.side_effect = KeyError

    # Act
    result = Font.is_registered("")

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("")
