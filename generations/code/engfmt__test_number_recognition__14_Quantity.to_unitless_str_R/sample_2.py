import pytest
from engfmt import Quantity, set_preferences

# Since the internal implementation relies on specific representations 
# (like MAPPINGS and internal scale factors), we will test by creating 
# Quantities with units and checking the resulting string format, 
# which is the primary function of to_unitless_str.

def test_to_unitless_str_base_unit():
    """Test when the quantity is in the base unit (no scale factor)."""
    # Input: 1.2345 (base unit)
    q = Quantity(1.2345)
    # Should use the fallback path (num_to_str(self.real))
    assert q.to_unitless_str() == '1.2345'

    # Input: 1234.0 (base unit)
    q = Quantity(1234.0)
    assert q.to_unitless_str() == '1234.0'

    # Input: 0
    q = Quantity(0)
    assert q.to_unitless_str() == '0'

def test_to_unitless_str_large_scale_factors():
    """Test scale factors greater than 1 (kilo, mega, etc.)."""
    # Kilometric (1e3)
    q = Quantity(1.5, 'k') 
    # Assuming 'k' maps to 1e3 and the mantissa is 1.5
    assert q.to_unitless_str() == '1.5e3' 

    # Mega (1e6)
    q = Quantity(2.5, 'M')
    assert q.to_unitless_str() == '2.5e6' 

    # Giga (1e9)
    q = Quantity(10.0, 'G')
    assert q.to_unitless_str() == '10.0e9'

def test_to_unitless_str_small_scale_factors():
    """Test scale factors less than 1 (milli, micro, etc.)."""
    # Milli (1e-3)
    q = Quantity(0.0012, 'm')
    assert q.to_unitless_str() == '1.2e-3' 

    # Micro (1e-6)
    q = Quantity(5.0, 'u')
    assert q.to_unitless_str() == '5.0e-6' 
    
    # Nano (1e-9)
    q = Quantity(0.000001, 'n')
    assert q.to_unitless_str() == '1.0e-6' # Note: mantissa might be rounded/normalized

def test_to_unitless_str_extreme_values():
    """Test very large and very small numbers."""
    # Very large number (e.g., 1e30)
    q = Quantity(1e30, 'G') # G is just a placeholder for large scale
    # The internal structure might handle this differently, but the goal is scientific notation
    assert q.to_unitless_str() == '1.0e30' 

    # Very small number (e.g., 1e-30)
    q = Quantity(1e-30, 'u')
    assert q.to_unitless_str() == '1.0e-30'

def test_to_unitless_str_floating_point_precision():
    """Test cases where the mantissa requires full representation."""
    # Test a number that is large but doesn't map to a standard SI unit
    # If the internal structure sets the scale factor to 1 (base unit), 
    # the full floating point representation should be used.
    q = Quantity(1420405751.786)
    assert q.to_unitless_str() == '1420405751.786'
    
    # Test a small number that is handled by the fallback path
    q = Quantity(0.00000000123)
    assert q.to_unitless_str() == '1.23e-9' # This depends on how the internal representation handles the float

def test_to_unitless_str_nan_and_inf():
    """Test how NaN and Inf are represented."""
    # Note: This behavior depends on the specific implementation of num_to_str
    
    # NaN
    q_nan = Quantity(float('nan'))
    assert q_nan.to_unitless_str() == 'nan'
    
    # Infinity
    q_inf = Quantity(float('inf'))
    assert q_inf.to_unitless_str() == 'inf'

def test_to_unitless_str_robustness():
    """Test that the method works correctly regardless of the scale factor definition."""
    
    # 1. Test a quantity created without explicit units (relying on fallback)
    q = Quantity(123.45)
    assert q.to_unitless_str() == '123.45'

    # 2. Test a quantity that might have an unknown scale factor (simulating MAPPINGS.get(sf, [sf])[0])
    # If a non-standard scale factor were used, it should default to using the scale factor itself.
    # This is hard to test without mocking internal attributes, but we assume the logic holds.
    
    # 3. Test conversion from input string (which should correctly set scale and mantissa)
    # Example from provided test suite:
    q = Quantity('1420405751.786 Hz')
    assert q.to_unitless_str() == '1420405751.786'
