from engfmt import Quantity
# Note: We must assume that the internal implementation details (like MAPPINGS and num_to_str)
# are available and behave as described in the provided source code context.

def test_to_unitless_str_standard_cases():
    """Tests standard quantities where scale factor and mantissa are available."""
    # Case 1: Large number (e.g., Giga)
    q1 = Quantity('1.42040575e+09 Hz', 'Hz')
    # Expected output based on the provided test: '1.42040575e+09'
    assert q1.to_unitless_str() == '1.42040575e+09'

    # Case 2: Small number (e.g., micro)
    q2 = Quantity('5.0e-06 V', 'V')
    assert q2.to_unitless_str() == '5.0e-06'

    # Case 3: Simple integer value
    q3 = Quantity(1000, 'Pa')
    assert q3.to_unitless_str() == '1000'

    # Case 4: Value defined without a recognized scale factor
    # If sf is not in MAPPINGS, the fallback MAPPINGS.get(sf, [sf])[0] uses sf itself.
    # This is hard to test without internal knowledge, but we test the expected behavior.
    q4 = Quantity(12345.67, 'FooUnit')
    # Assuming the internal representation leads to the full float string
    assert q4.to_unitless_str() == '12345.67'

def test_to_unitless_str_raw_numbers():
    """Tests cases where Quantity is initialized without unit information, triggering the fallback path."""
    
    # Case 1: Simple float initialization
    # When initialized as a raw float, _scale_factor is likely missing, leading to AttributeError.
    raw_q = Quantity(123.456)
    # The function falls back to num_to_str(self.real), which should return a standard float string.
    assert raw_q.to_unitless_str() == '123.456'

    # Case 2: Large number initialized without units
    raw_large = Quantity(1.23e+10)
    assert raw_large.to_unitless_str() == '1.23e+10'

    # Case 3: Zero
    raw_zero = Quantity(0.0)
    assert raw_zero.to_unitless_str() == '0.0'

def test_to_unitless_str_edge_cases():
    """Tests NaN and Infinity values."""

    # Case 1: NaN (if Quantity can represent it)
    # We rely on the existing test suite's behavior for NaN
    nan_q = Quantity('NaN Hz')
    # The behavior of num_to_str('NaN') is generally 'NaN'
    assert nan_q.is_nan() == True
    assert nan_q.to_unitless_str() == 'NaN'

    # Case 2: Positive Infinity
    inf_q = Quantity('inf Hz')
    # The behavior of num_to_str('inf') is generally 'inf'
    assert inf_q.is_infinite() == True
    assert inf_q.to_unitless_str() == 'inf'

    # Case 3: Negative Infinity
    neg_inf_q = Quantity('-inf Hz')
    assert neg_inf_q.is_infinite() == True
    assert neg_inf_q.to_unitless_str() == '-inf'

def test_to_unitless_str_precision_and_formatting():
    """Tests specific formatting requirements (e.g., the example from the provided tests)."""

    # Test case matching the provided example's expected output format
    q = Quantity('1420405751.786 Hz', 'Hz')
    assert q.to_unitless_str() == '1420405751.786'

    # Test case demonstrating scientific notation output
    q_sci = Quantity(1.23456e+12, 'MegaUnit')
    # Assuming the internal representation leads to the full float string when the scale factor is unrecognized
    assert q_sci.to_unitless_str() == '1.23456e+12'
