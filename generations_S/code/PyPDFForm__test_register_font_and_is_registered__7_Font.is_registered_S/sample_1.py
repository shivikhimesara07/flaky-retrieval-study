import pytest
from unittest.mock import MagicMock, patch
import sys

# --- Setup Pathing for PyPDFForm ---
# Assuming the test file is run from the project root or a location where PyPDFForm is importable.
# We manually ensure the module can be found for testing purposes.
sys.path.append("PyPDFForm")

# --- Imports ---
# We need to import the class and the dependency (pdfmetrics)
from PyPDFForm.core.font import Font
# We need a mock for pdfmetrics since it's an external dependency
# We will use patch to target where the dependency is used inside Font.

@pytest.fixture
def mock_pdfmetrics_success():
    """Fixture to mock pdfmetrics.getFont to always succeed."""
    mock = MagicMock()
    # Ensure the mocked function returns something truthy (a dummy font object)
    mock.return_value = MagicMock(name="MockFontObject")
    
    # Patch the dependency where it is used (within the font module)
    with patch('PyPDFForm.core.font.pdfmetrics', mock) as mocked_pdfmetrics:
        yield mocked_pdfmetrics

@pytest.fixture
def mock_pdfmetrics_failure():
    """Fixture to mock pdfmetrics.getFont to always raise KeyError."""
    mock = MagicMock()
    # Configure the mock to raise the specific exception
    mock.side_effect = KeyError
    
    with patch('PyPDFForm.core.font.pdfmetrics', mock) as mocked_pdfmetrics:
        yield mocked_pdfmetrics


def test_is_registered_when_font_exists(mock_pdfmetrics_success):
    """
    Test case where pdfmetrics successfully finds the font, returning True.
    """
    font_name = "Arial-Bold"
    
    # Since the mock is set up to succeed, we just call the function
    result = Font.is_registered(font_name)
    
    assert result is True
    # Verify that getFont was actually called with the correct argument
    mock_pdfmetrics_success.getFont.assert_called_once_with(font_name)


def test_is_registered_when_font_does_not_exist(mock_pdfmetrics_failure):
    """
    Test case where pdfmetrics raises KeyError, returning False.
    """
    font_name = "MissingFont"
    
    # Since the mock is set up to raise KeyError, we just call the function
    result = Font.is_registered(font_name)
    
    assert result is False
    # Verify that getFont was called
    mock_pdfmetrics_failure.getFont.assert_called_once_with(font_name)


def test_is_registered_with_empty_string_input(mock_pdfmetrics_failure):
    """
    Test case for an edge input (empty string). 
    We expect the underlying pdfmetrics library to raise an exception (KeyError 
    or similar), which should be caught and result in False.
    """
    font_name = ""
    
    # Even if the underlying library might raise KeyError or TypeError, 
    # our current implementation only handles KeyError. We use the failure mock
    # which raises KeyError.
    result = Font.is_registered(font_name)
    
    assert result is False
    # Check that the underlying call was made
    mock_pdfmetrics_failure.getFont.assert_called_once_with(font_name)


def test_is_registered_with_non_string_input_raises_type_error_if_getfont_raises(mock_pdfmetrics_success):
    """
    Test case where input type is incorrect (e.g., None). 
    This tests robustness if the underlying pdfmetrics raises TypeError 
    instead of KeyError.
    """
    # We need a fresh mock setup that simulates a TypeError
    mock = MagicMock()
    mock.side_effect = TypeError("Expected string input")
    
    with patch('PyPDFForm.core.font.pdfmetrics', mock):
        # Since the implementation only handles KeyError, a TypeError will propagate
        with pytest.raises(TypeError):
            Font.is_registered(None)
            
    # We assert that the method was called
    mock.getFont.assert_called_once()
