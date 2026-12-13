import pytest
from unittest.mock import patch, MagicMock
from PyPDFForm.core.font import Font

# We need to mock the external dependency pdfmetrics
# Since Font uses pdfmetrics.getFont, we must patch where Font is defined.

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_available(mock_pdfmetrics):
    """
    Tests that is_registered returns True when pdfmetrics.getFont succeeds.
    """
    # Setup the mock to return successfully when called
    mock_pdfmetrics.getFont.return_value = "mocked_font_data"

    # Call the method
    result = Font.is_registered("TestFont")

    # Assertions
    assert result is True
    # Verify that the underlying function was called with the correct argument
    mock_pdfmetrics.getFont.assert_called_once_with("TestFont")

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_when_font_is_not_available(mock_pdfmetrics):
    """
    Tests that is_registered returns False when pdfmetrics.getFont raises KeyError.
    """
    # Setup the mock to raise the expected exception
    mock_pdfmetrics.getFont.side_effect = KeyError("Font not found")

    # Call the method
    result = Font.is_registered("MissingFont")

    # Assertions
    assert result is False
    # Verify that the underlying function was called
    mock_pdfmetrics.getFont.assert_called_once_with("MissingFont")

def test_is_registered_with_empty_string():
    """
    Tests the behavior when an empty string is passed as font name.
    (This implicitly relies on mocking pdfmetrics to simulate the KeyError for robustness)
    """
    # We need a dedicated mock for this case if we want to ensure the implementation handles it
    with patch('PyPDFForm.core.font.pdfmetrics') as mock_pdfmetrics:
        # Simulate the failure case (which an empty string would likely cause)
        mock_pdfmetrics.getFont.side_effect = KeyError("Empty name")

        result = Font.is_registered("")
        assert result is False
        mock_pdfmetrics.getFont.assert_called_once_with("")
