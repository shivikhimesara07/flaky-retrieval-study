import pytest
from unittest.mock import patch
# We must import the class under test.
from engfmt import Quantity

# --- Mocking necessary dependencies from engfmt.py ---
# Since we do not have the full engfmt.py, we must provide minimal context
# for the globals used in the SUT (to_unitless_str).

# A sample mapping structure
MAPPINGS = {
    1: 'K',
    10: 'M',
    0.1: 'm',
}

# A mock implementation of num_to_str, which is used in the AttributeError fallback
def num_to_str(real_value):
    return f"Fallback_{real_value}"

# Patch the global dependencies into the test environment
@pytest.fixture(autouse=True)
def setup_mocks():
    """Ensures MAPPINGS and num_to_str are available when testing Quantity."""
    import sys
    # Manually inject the mocks into the module where Quantity resides
    # This is necessary because the SUT relies on them being globally accessible
    # in the scope of the engfmt module.
    sys.modules['engfmt'].MAPPINGS = MAPPINGS
    sys.modules['engfmt'].num_to_str = num_to_str


@pytest.fixture
def quantity_with_sf(self):
    """Fixture for a Quantity object with a defined scale factor."""
    q = Quantity()
    q._scale_factor = 10
    q._mantissa = 5.5
    return q

@pytest.fixture
def quantity_no_sf(self):
    """Fixture for a Quantity object where the scale factor is missing."""
    q = Quantity()
    # Do NOT set _scale_factor
    q._mantissa = 1.23
    return q


def test_to_unitless_str_success_known_sf(quantity_with_sf):
    """
    Tests successful rendering when the scale factor is known and in MAPPINGS.
    """
    # q._scale_factor = 10 (which is in MAPPINGS)
    result = quantity_with_sf.to_unitless_str()
    # Expected: _mantissa + MAPPINGS[sf]
    assert result == "5.5M"


def test_to_unitless_str_success_unknown_sf(quantity_with_sf):
    """
    Tests successful rendering when the scale factor is present but NOT in MAPPINGS.
    It should fall back to using the SF itself as the unit string.
    """
    q = Quantity()
    q._scale_factor = 999.9
    q._mantissa = 1.0
    result = q.to_unitless_str()
    # Expected: _mantissa + MAPPINGS.get(sf, [sf])[0]
    assert result == "1.0999.9"


def test_to_unitless_str_fallback_attribute_error(quantity_no_sf):
    """
    Tests the AttributeError fallback when _scale_factor is missing.
    The method should call num_to_str(self.real).
    """
    # We rely on the mocked num_to_str
    real_value = quantity_no_sf.real
    expected_result = f"Fallback_{real_value}"
    
    result = quantity_no_sf.to_unitless_str()
    
    # Ensure the fallback mechanism was correctly used
    assert result == expected_result


def test_to_unitless_str_mantissa_precision():
    """
    Tests that the mantissa is correctly included in the output string.
    """
    q = Quantity()
    q._scale_factor = 1
    q._mantissa = 0.00123
    result = q.to_unitless_str()
    assert result == "0.00123K"
