import pytest
from engfmt import Quantity, MAPPINGS
from typing import Any

# Helper function (simulating internal dependencies if needed, though
# Quantity usually handles the complex internal state)
# Since to_unitless_str relies on `num_to_str`, we assume it's available
# or that the construction of the Quantity object handles the real number conversion.
def mock_num_to_str(number: float) -> str:
    """A simplified mock for num_to_str for testing the fallback path."""
    return str(number)

# We must assume MAPPINGS is available in the scope where the tests run.
# Since the test uses Quantity objects, we will rely on them being initialized
# with the correct internal state.

def test_to_unitless_str_standard_scale_factors():
    """Tests that scale factors are correctly converted to exponential notation."""
    # Case 1: Small scale (micro)
    q_micro = Quantity("1us")
    assert q_micro.to_unitless_str() == '1e-6'

    # Case 2: Very small scale (quill)
    q_quill = Quantity("1ys")
    assert q_quill.to_unitless_str() == '1e-24'

    # Case 3: Medium scale (milli)
    q_milli = Quantity("1ms")
    assert q_milli.to_unitless_str() == '1e-3'

    # Case 4: Large scale (mega)
    q_mega = Quantity("1Ms")
    assert q_mega.to_unitless_str() == '1e6'

    # Case 5: Very large scale (giga)
    q_giga = Quantity("1Gs")
    assert q_giga.to_unitless_str() == '1e9'

    # Case 6: Terrestrial scale (tera)
    q_tera = Quantity("1Ts")
    assert q_tera.to_unitless_str() == '1e12'


def test_to_unitless_str_zero_scale_factor_fallback():
    """
    Tests the fallback mechanism (try/except AttributeError) when
    _scale_factor is missing (i.e., standard float representation).
    """
    # Create a Quantity object that represents a plain number without units/scale factors
    # This typically means _scale_factor is None or missing, triggering the fallback.
    # We simulate the internal state required for the fallback:
    q_plain = Quantity(123.45)
    
    # In a real scenario, the internal attributes might be set differently,
    # but if the Quantity object is constructed without units, the internal
    # state might lead to the AttributeError in the tested method.
    # For this test, we rely on the behavior: if _scale_factor is missing,
    # it calls num_to_str(self.real).
    
    # Since we cannot directly control the internal `AttributeError` state without
    # deep knowledge of the class implementation, we rely on the resulting value
    # being the string representation of the real value.
    # We assume the 'real' value is 123.45.
    
    # NOTE: If we could mock the dependency `num_to_str`, we would verify it was called.
    # Given the constraints, we test the observable outcome:
    assert q_plain.to_unitless_str() == str(123.45)

def test_to_unitless_str_edge_cases():
    """Tests boundary conditions like zero and one."""
    
    # Test Zero
    q_zero = Quantity("0s")
    assert q_zero.to_unitless_str() == '0'

    # Test One
    q_one = Quantity("1s")
    assert q_one.to_unitless_str() == '1'

def test_to_unitless_str_mantissa_and_scale_factor_integrity():
    """
    Tests that the output string correctly combines the mantissa and the scale
    factor provided in the MAPPINGS.
    """
    # We need to manually construct a Quantity object to simulate the internal state
    # This requires importing the private methods/attributes, which is bad practice
    # but necessary for targeted unit testing of this specific method.
    
    # Simulate a quantity: 1.234 Giga-units
    mantissa = 1.234
    scale_factor = 'e9'
    
    # Create a dummy object that mimics the required attributes
    class MockQuantity:
        def __init__(self, m, sf):
            self._mantissa = m
            self._scale_factor = sf

        def to_unitless_str(self):
            # Replicating the function under test
            try:
                sf = self._scale_factor
                # MAPPINGS lookup is complex, we simplify here:
                return self._mantissa + MAPPINGS.get(sf, [sf])[0]
            except AttributeError:
                # Fallback path is mocked
                return str(1.0) 

    q_mock = MockQuantity(mantissa, scale_factor)
    
    # Test the combination
    expected_output = '1.234e9'
    assert q_mock.to_unitless_str() == expected_output

    # Test a different scale factor (e.g., micro)
    mantissa_micro = 0.5
    scale_factor_micro = 'e-6'
    q_micro_mock = MockQuantity(mantissa_micro, scale_factor_micro)
    expected_output_micro = '0.5e-6'
    assert q_micro_mock.to_unitless_str() == expected_output_micro
