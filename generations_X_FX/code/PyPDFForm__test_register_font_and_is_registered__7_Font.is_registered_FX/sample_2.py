import os
import pytest
from PyPDFForm.core.font import Font as FontCore

@pytest.fixture
def font_samples():
    """Fixture to locate the font sample directory."""
    # Assuming this test file is in tests/unit/
    return os.path.join(os.path.dirname(__file__), "..", "..", "font_samples")

def test_is_registered_when_font_is_registered(font_samples):
    """
    Tests that is_registered returns True after a font has been registered.
    """
    font_name = "LiberationSerif"
    font_path = os.path.join(font_samples, f"{font_name}-Regular.ttf")

    # 1. Register the font
    with open(font_path, "rb+") as f:
        FontCore().register_font(font_name, f.read())

    # 2. Check if it is registered
    assert FontCore().is_registered(font_name) is True

def test_is_registered_when_font_is_not_registered(font_samples):
    """
    Tests that is_registered returns False for a font that has not been registered.
    """
    # Use a clearly non-existent font name
    non_existent_font_name = "NonExistentFont123"

    # Ensure no registration happens before the check
    assert FontCore().is_registered(non_existent_font_name) is False

def test_is_registered_with_different_font(font_samples):
    """
    Tests the functionality using a different font sample available in the directory.
    (Using Helvetica for demonstration if available, otherwise stick to the known one)
    """
    # If we assume 'Arial-Regular.ttf' exists for robustness
    font_name = "Arial"
    font_path = os.path.join(font_samples, f"{font_name}-Regular.ttf")

    # Only run if the test environment has this specific font file
    if os.path.exists(font_path):
        # 1. Register the font
        with open(font_path, "rb+") as f:
            FontCore().register_font(font_name, f.read())

        # 2. Check if it is registered
        assert FontCore().is_registered(font_name) is True
    else:
        # Skip test if expected font file is missing
        pytest.skip(f"Skipping test: Font file {font_path} not found.")
