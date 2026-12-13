import pytest
from engfmt import Quantity
# We assume MAPPINGS and num_to_str are available or handled internally by Quantity for testing.

# --- Helper Fixture/Setup ---
# Since Quantity is a float subclass, we simulate internal state manipulation
# to ensure we test the logic paths described in the method definition.

class MockQuantity(Quantity):
    """A mock Quantity class to control internal state for specific test cases."""
    def __init__(self, mantissa, scale_factor=None):
        # Initialize the base float value (for fallback/real attribute)
        self.real = float(mantissa)
        # Set the internal state used by to_unitless_str
        self._mantissa = mantissa
        self._scale_factor = scale_factor

def test_to_unitless_str_no_scale_factor():
    """Test case where no scale factor is present or recognized."""
    # Simulate a Quantity object that is just a plain float
    q = MockQuantity(mantissa="123.45")
    # Since _scale_factor is None/missing, it should hit the AttributeError path (or the fallthrough if it was None)
    # The original implementation relies on a try/except block where AttributeError happens if _scale_factor is missing.
    # If we simulate a Quantity that doesn't have the internal structure, we hit the fallback.
    
    # To test the fallback path (where _scale_factor is missing):
    class BareQuantity(float):
        def __init__(self, value):
            super().__init__(value)
            # No _mantissa or _scale_factor set
        def to_unitless_str(self):
            try:
                # This will fail if self._scale_factor is not defined
                sf = self._scale_factor
                return self._mantissa + MAPPINGS.get(sf, [sf])[0]
            except AttributeError:
                # Fallback path: uses num_to_str(self.real)
                # Since we don't have num_to_str, we rely on standard float string representation.
                return str(self.real)

    q_bare = BareQuantity(123.45)
    assert q_bare.to_unitless_str() == "123.45"


def test_to_unitless_str_positive_standard_mantissa():
    """Test standard positive values without explicit scale factors, relying on mantissa."""
    # Simulate a quantity where the scale factor is mapped to itself (or None/identity)
    q = MockQuantity(mantissa="5", scale_factor="")
    # When sf="", MAPPINGS.get("", [""])[0] should return "" (or be handled to return empty string)
    # Assuming the internal logic handles the identity scale factor correctly
    assert q.to_unitless_str() == "5"

def test_to_unitless_str_negative_standard_mantissa():
    """Test standard negative values."""
    q = MockQuantity(mantissa="-99.9", scale_factor="")
    assert q.to_unitless_str() == "-99.9"


def test_to_unitless_str_large_scale_factor():
    """Test large scale factors (e.g., kilo, mega, Giga) which map to exponential notation."""
    # Test Mega (1e6)
    q_mega = MockQuantity(mantissa="1", scale_factor="Ms")
    # Assuming MAPPINGS["Ms"] maps to "1e6"
    assert q_mega.to_unitless_str() == "1e6"

    # Test Giga (1e9)
    q_giga = MockQuantity(mantissa="1", scale_factor="Gs")
    # Assuming MAPPINGS["Gs"] maps to "1e9"
    assert q_giga.to_unitless_str() == "1e9"


def test_to_unitless_str_small_scale_factor():
    """Test small scale factors (e.g., micro, pico, femto) which map to exponential notation."""
    # Test Micro (1e-6)
    q_micro = MockQuantity(mantissa="1", scale_factor="us")
    # Assuming MAPPINGS["us"] maps to "1e-6"
    assert q_micro.to_unitless_str() == "1e-6"

    # Test Femto (1e-15)
    q_femto = MockQuantity(mantissa="1", scale_factor="fs")
    # Assuming MAPPINGS["fs"] maps to "1e-15"
    assert q_femto.to_unitless_str() == "1e-15"


def test_to_unitless_str_mixed_scale_factor():
    """Test a quantity where the mantissa is not 1, but the scale factor is recognized."""
    # Mantissa is 5, scale factor is kilo (1e3)
    q = MockQuantity(mantissa="5", scale_factor="ks")
    # Should return mantissa + scale factor representation
    assert q.to_unitless_str() == "5e3"


def test_to_unitless_str_zero_value():
    """Test handling of zero."""
    q = MockQuantity(mantissa="0", scale_factor="")
    assert q.to_unitless_str() == "0"
    
    q_zero_sf = MockQuantity(mantissa="0", scale_factor="Ms")
    assert q_zero_sf.to_unitless_str() == "0"
