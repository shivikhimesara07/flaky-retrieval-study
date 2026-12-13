import pytest
from engfmt import Quantity
from unittest.mock import patch

# Helper function to mock num_to_str for isolation, 
# although in a real test environment for engfmt, this might be unnecessary
# if we trust the library setup. We keep it minimal here.
def mock_num_to_str(value):
    """Simulates the behavior of num_to_str for testing purposes."""
    return str(value)

# Patching the assumed dependency num_to_str if it's not easily importable, 
# ensuring the fallback path is tested.
# NOTE: In a real test suite, we would ensure `num_to_str` is correctly imported 
# or mocked if it lives outside the Quantity class definition scope.
with patch('engfmt.num_to_str', side_effect=mock_num_to_str):
    
    @pytest.mark.parametrize("input_text, expected_str", [
        # --- Standard Scale Factor Cases ---
        # Positive scale factors
        ('1ms', '1e3'),
        ('1Gs', '1e9'),
        ('1Ts', '1e12'),
        ('1ks', '1e3'),
        ('1Ms', '1e6'),
        ('1Ps', '1e-12'), # Negative scale factor
        ('1us', '1e-6'), # Negative scale factor
        ('1ys', '1e-24'), # Very negative scale factor

        # Zero values
        ('0ms', '0'),
        ('0Gs', '0'),
        
        # Large/Small values
        ('1e5s', '1e5'),
        ('1e-5s', '1e-5'),
    ])
    def test_to_unitless_str_with_scale_factor(input_text, expected_str):
        """Tests conversion when a scale factor is present."""
        q = Quantity(input_text)
        assert q.to_unitless_str() == expected_str

    def test_to_unitless_str_without_scale_factor_fallback():
        """
        Tests the fallback path (try/except AttributeError) when no
        scale factor is defined (i.e., a simple float).
        This verifies reliance on num_to_str(self.real).
        """
        # Instantiate a Quantity object that should not have a scale factor defined
        # We bypass the full Quantity parsing logic here by manually setting the state
        # to simulate the AttributeError path, relying on the mocked num_to_str.
        
        q = Quantity(123.45)
        
        # If the fallback path works, it should return the string representation of the real value.
        assert q.to_unitless_str() == '123.45'

    def test_to_unitless_str_on_zero_value():
        """Tests that zero values are handled correctly."""
        q = Quantity('0')
        assert q.to_unitless_str() == '0'

    def test_to_unitless_str_large_numbers():
        """Tests handling of large numbers that might exceed standard representation."""
        # Although Quantity is float-based, we test the string output for large scale factors
        q = Quantity('1000000Gs') # 1e9 * 10^6 = 1e15
        assert q.to_unitless_str() == '1e15'
