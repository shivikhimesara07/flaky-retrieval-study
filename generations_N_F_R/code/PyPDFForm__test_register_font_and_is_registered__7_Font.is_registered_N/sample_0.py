import pytest
from unittest.mock import patch
from PyPDFForm.core.font import Font

# We need to patch the 'pdfmetrics' module which Font relies on.
# Since we don't have the actual implementation of pdfmetrics, we assume
# it is imported within core/font.py, and we target the path where it is used.

@pytest.fixture
def mock_pdfmetrics():
    """Fixture to patch pdfmetrics used by Font.is_registered."""
    # We patch the module where it is *used*, which is PyPDFForm.core.font
    with patch('PyPDFForm.core.font.pdfmetrics') as mock:
        yield mock


def test_is_registered_true_when_font_exists(mock_pdfmetrics):
    """
    Tests that is_registered returns True when getFont successfully finds the font.
    """
    # Arrange: Ensure getFont does not raise an exception.
    # We don't care what it returns, only that it completes execution.
    mock_pdfmetrics.getFont.return_value = "MockFontObject"

    font_name = "Times-Roman"

    # Act
    result = Font.is_registered(font_name)

    # Assert
    assert result is True
    # Ensure the underlying function was called with the correct argument
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


def test_is_registered_false_when_font_does_not_exist(mock_pdfmetrics):
    """
    Tests that is_registered returns False when getFont raises a KeyError.
    """
    # Arrange: Configure getFont to raise KeyError, simulating a missing font.
    mock_pdfmetrics.getFont.side_effect = KeyError

    font_name = "NonExistentFont"

    # Act
    result = Font.is_registered(font_name)

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


def test_is_registered_edge_case_empty_string(mock_pdfmetrics):
    """
    Tests the behavior when an empty string is passed.
    (In a real scenario, this usually results in a KeyError).
    """
    # Arrange: Force a KeyError for the empty string case
    mock_pdfmetrics.getFont.side_effect = KeyError

    font_name = ""

    # Act
    result = Font.is_registered(font_name)

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)
