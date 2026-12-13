import pytest
from unittest.mock import patch, MagicMock
from PyPDFForm.core.font import Font

# Define a fixture to set up the mock environment for pdfmetrics
@pytest.fixture(autouse=True)
def mock_pdfmetrics():
    """Mocks the pdfmetrics module used by Font.is_registered."""
    # We need to patch the module where Font is defined, which means patching 
    # where pdfmetrics is accessed (in PyPDFForm.core.font).
    with patch('PyPDFForm.core.font.pdfmetrics') as mock_metrics:
        yield mock_metrics

def test_is_registered_when_font_is_found_returns_true(mock_pdfmetrics):
    """
    Test case where pdfmetrics.getFont successfully returns a font object.
    """
    # Arrange: Simulate successful lookup
    mock_font_object = MagicMock()
    mock_pdfmetrics.getFont.return_value = mock_font_object

    # Act
    result = Font.is_registered("Helvetica")

    # Assert
    assert result is True
    # Verify that getFont was called exactly once with the correct argument
    mock_pdfmetrics.getFont.assert_called_once_with("Helvetica")

def test_is_registered_when_font_is_not_found_returns_false(mock_pdfmetrics):
    """
    Test case where pdfmetrics.getFont raises a KeyError.
    """
    # Arrange: Simulate failure (KeyError)
    mock_pdfmetrics.getFont.side_effect = KeyError("Font not found")

    # Act
    result = Font.is_registered("NonExistentFont")

    # Assert
    assert result is False
    # Verify that getFont was called
    mock_pdfmetrics.getFont.assert_called_once_with("NonExistentFont")

def test_is_registered_handles_empty_string_input(mock_pdfmetrics):
    """
    Test case for edge input (empty string). This typically results in a KeyError 
    in real PDF libraries if no font is registered under the empty name.
    """
    # Arrange: Simulate failure (KeyError)
    mock_pdfmetrics.getFont.side_effect = KeyError("Empty font name not found")

    # Act
    result = Font.is_registered("")

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("")

def test_is_registered_handles_case_sensitivity_if_required(mock_pdfmetrics):
    """
    Test case to ensure the underlying mechanism (getFont) is tested correctly
    regardless of case, assuming the library handles case insensitivity or 
    is strictly case sensitive. We assume the mock reflects the behavior.
    
    We simulate a case where a font name might be registered but requested with wrong casing.
    """
    # Arrange: Simulate failure (KeyError) for a specific casing
    mock_pdfmetrics.getFont.side_effect = KeyError("Case mismatch")

    # Act
    result = Font.is_registered("not_registered_case")

    # Assert
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with("not_registered_case")
