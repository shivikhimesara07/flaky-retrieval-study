import pytest
from unittest.mock import patch, MagicMock
from PyPDFForm.core.font import Font

# Since Font.is_registered relies on pdfmetrics.getFont, we must patch pdfmetrics.
# We assume that pdfmetrics is available in the environment where the module is used.
# We will patch it globally for the tests.

@pytest.fixture
def mock_pdfmetrics():
    """A mock object representing pdfmetrics."""
    mock_pdfmetrics = MagicMock()
    return mock_pdfmetrics

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_found(mock_pdfmetrics):
    """
    Tests that is_registered returns True when the font is successfully found by pdfmetrics.
    """
    # Arrange: Make getFont return a dummy object (success)
    mock_pdfmetrics.getFont.return_value = "FontObject"

    # Act
    result = Font.is_registered("TestFont")

    # Assert
    assert result is True
    mock_pdfmetrics.getFont.assert_called_with("TestFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_not_found(mock_pdfmetrics):
    """
    Tests that is_registered returns False when pdfmetrics raises a KeyError.
    """
    # Arrange: Make getFont raise a KeyError (failure)
    mock_pdfmetrics.getFont.side_effect = KeyError

    # Act
    result = Font.is_registered("NonExistentFont")

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_with("NonExistentFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_with_empty_string(mock_pdfmetrics):
    """
    Tests the behavior when an empty string is passed as font name.
    (An empty string should typically not be a registered font).
    """
    # Arrange: Force KeyError for empty string
    mock_pdfmetrics.getFont.side_effect = KeyError

    # Act
    result = Font.is_registered("")

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_with("")
