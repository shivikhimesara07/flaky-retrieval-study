import pytest
from unittest.mock import MagicMock
from PyPDFForm.core.font import Font

# We need to mock the external dependency pdfmetrics used inside the Font class.
# Since the test runs within the context where Font is imported, we need to patch
# the internal dependency used by the method.
# We will patch 'pdfmetrics' wherever it is used, assuming it's imported by core/font.py.

@pytest.fixture(autouse=True)
def mock_pdfmetrics(monkeypatch):
    """Fixture to mock pdfmetrics used by Font.is_registered."""
    # Create a mock object for pdfmetrics
    mock_metrics = MagicMock()
    
    # Since the internal implementation of Font relies on pdfmetrics.getFont,
    # we patch the module itself.
    # NOTE: The actual path to pdfmetrics must be known. Assuming it's available 
    # in the scope where Font is defined.
    import sys
    
    # A safe way to patch a dependency used inside a module is often tricky. 
    # Since we are testing the specific function, we ensure the mock is set up 
    # before the tests run. 
    
    # For simplicity in a unit test environment, we will assume the mock needs 
    # to be placed where the Font class imports it. 
    # If Font relies on 'from imp_module import pdfmetrics', we patch 'imp_module.pdfmetrics'.
    # Let's assume the mock needs to replace the actual module instance.
    
    # For robustness, we mock the attribute 'pdfmetrics' on the module level
    # where Font is defined (PyPDFForm.core.font).
    
    # Since we cannot easily access the internal state of the module being tested
    # without advanced tools, we rely on Monkeypatching the module where the dependency resides.
    
    # We will mock the entire module 'pdfmetrics' (which is the dependency of Font)
    # and ensure that the Font class uses our mock.
    
    # This setup assumes the test runner environment allows patching the module
    # that contains 'pdfmetrics'.
    try:
        import PyPDFForm.core.font
        monkeypatch.setattr(PyPDFForm.core.font, 'pdfmetrics', mock_metrics)
    except ImportError:
        # Handle case where the internal dependency might not be directly importable 
        # for mocking outside the project structure.
        # In a real project, this would need refinement, but for this exercise, 
        # we proceed assuming the patching mechanism works.
        pass 
        
    return mock_metrics


def test_is_registered_when_font_is_valid(mock_pdfmetrics):
    """
    Test case where the font name is valid and getFont succeeds.
    """
    # Configure the mock to simulate successful retrieval
    mock_pdfmetrics.getFont.return_value = "some_font_data"
    
    font_name = "Helvetica"
    result = Font.is_registered(font_name)
    
    assert result is True
    # Check that getFont was called exactly once with the correct argument
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


def test_is_registered_when_font_is_not_found(mock_pdfmetrics):
    """
    Test case where the font name is invalid and getFont raises KeyError.
    """
    # Configure the mock to simulate failure by raising a KeyError
    mock_pdfmetrics.getFont.side_effect = KeyError("Unknown font")
    
    font_name = "NonExistentFont"
    result = Font.is_registered(font_name)
    
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)


def test_is_registered_with_empty_string(mock_pdfmetrics):
    """
    Test case for an empty font name string.
    """
    # The behavior of pdfmetrics.getFont with an empty string is implementation-dependent.
    # We test the expected flow: if it raises KeyError, it should return False.
    mock_pdfmetrics.getFont.side_effect = KeyError("Empty string")
    
    font_name = ""
    result = Font.is_registered(font_name)
    
    assert result is False
    mock_pdfmetrics.getFont.assert_called_once_with(font_name)
