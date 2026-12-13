import pytest
from engfmt import Quantity, MAPPINGS # Assuming MAPPINGS is accessible for verification

# --- Mocking Setup ---
# Since we cannot easily mock internal methods like num_to_str without the full engfmt source,
# we will rely on manipulating the Quantity object's internal state or using Quantity instantiation
# to test the logic paths (try/except).

class TestQuantityToUnitlessStr:
    """Tests for Quantity.to_unitless_str."""

    def test_no_scale_factor_path(self):
        """
        Test the path where _scale_factor is not set (AttributeError),
        triggering return of num_to_str(self.real).
        (e.g., a simple integer input)
        """
        # Initialize a Quantity without units/scale factor
        q = Quantity('123')
        # When no scale factor is present, the method falls back to str(self.real).
        # We assert against a standard string representation of the float.
        # Note: The exact string output depends on the internal implementation of num_to_str.
        # Assuming standard float conversion for simplicity here.
        expected = str(123.0)
        assert q.to_unitless_str() == expected

    def test_basic_scale_factor_path(self):
        """
        Test the path where _scale_factor is set and mapped (e.g., 'k' for kilo).
        (e.g., 1ks -> 1e3)
        """
        # Quantity('1ks') sets _scale_factor = 'k' and _mantissa = 1.0
        q = Quantity('1ks')
        # 'k' maps to '1e3'
        assert q.to_unitless_str() == '1e3'

    def test_negative_scale_factor_path(self):
        """
        Test the path where _scale_factor is set and mapped (e.g., 'm' for milli).
        (e.g., 1ms -> 1e-3)
        """
        # Quantity('1ms') sets _scale_factor = 'm' and _mantissa = 1.0
        q = Quantity('1ms')
        # 'm' maps to '1e-3'
        assert q.to_unitless_str() == '1e-3'

    def test_large_scale_factor_path(self):
        """
        Test a large scale factor (e.g., 'G' for giga).
        (e.g., 1Gs -> 1e9)
        """
        q = Quantity('1Gs')
        # 'G' maps to '1e9'
        assert q.to_unitless_str() == '1e9'

    def test_small_scale_factor_path(self):
        """
        Test a very small scale factor (e.g., 'y' for yocto).
        (e.g., 1ys -> 1e-24)
        """
        q = Quantity('1ys')
        # 'y' maps to '1e-24'
        assert q.to_unitless_str() == '1e-24'

    def test_unknown_scale_factor_fallback(self):
        """
        Test the fallback mechanism when _scale_factor exists but is not in MAPPINGS.
        The implementation uses MAPPINGS.get(sf, [sf])[0], meaning it returns
        the scale factor itself if not found in MAPPINGS.
        """
        # Create a Quantity object that is forced to use an unknown scale factor
        # This requires internal manipulation, simulating a malformed input
        q = Quantity(1.0)
        q._scale_factor = "unknown_sf"
        q._mantissa = 1.0

        # Since 'unknown_sf' is not in MAPPINGS, it should return the scale factor string itself.
        assert q.to_unitless_str() == "unknown_sf"

    def test_zero_quantity_no_scale_factor(self):
        """Test zero quantity when no scale factor is present."""
        q = Quantity('0')
        # Expect standard string conversion of 0.0
        assert q.to_unitless_str() == '0.0'

    def test_zero_quantity_with_scale_factor(self):
        """Test zero quantity when a scale factor is present."""
        q = Quantity('0ks')
        # Even if the scale factor maps to a large number, 0 mantissa should result in '0'
        assert q.to_unitless_str() == '0'
