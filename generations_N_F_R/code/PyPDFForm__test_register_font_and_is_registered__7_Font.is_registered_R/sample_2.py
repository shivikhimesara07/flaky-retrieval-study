import pytest
from unittest.mock import patch
from PyPDFForm.core.font import Font

# Since the implementation of Font.is_registered relies on an external object 'pdfmetrics',
# we must patch where pdfmetrics is used within the Font module.
# We assume 'pdfmetrics' is a module or object imported within PyPDFForm.core.font.

@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_positive_case_font_exists(mock_pdfmetrics):
    """
    Test case where the font name is registered and getFont succeeds.
    """
    # Configure the mock to simulate success (no exception raised)
    mock_pdfmetrics.getFont.return_value = "some_font_object"

    font_instance = Font()
    font_name = "RegisteredFontName"

    result = font_instance.is_registered(font_name)

    assert result is True
    # Ensure the underlying function was called exactly once
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_negative_case_font_does_not_exist(mock_pdfmetrics):
    """
    Test case where the font name is not registered and getFont raises KeyError.
    """
    # Configure the mock to simulate failure (KeyError)
    mock_pdfmetrics.getFont.side_effect = KeyError("Font not found")

    font_instance = Font()
    font_name = "NonExistentFont"

    result = font_instance.is_registered(font_name)

    assert result is False
    # Ensure the underlying function was called exactly once
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


@patch('PyPDFForm.core.font.pdfmetrics')
def test_is_registered_empty_string(mock_pdfmetrics):
    """
    Test case with an empty font name. This typically results in a KeyError.
    """
    # Simulate failure
    mock_pdfmetrics.getFont.side_effect = KeyError("Empty name")

    font_instance = Font()
    font_name = ""

    result = font_instance.is_registered(font_name)

    assert result is False
