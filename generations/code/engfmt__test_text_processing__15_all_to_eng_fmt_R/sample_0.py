import pytest
from engfmt import all_to_eng_fmt, all_from_eng_fmt

class Case:
    def __init__(self, name, flt, eng):
        self.name = name
        self.flt = flt
        self.eng = eng

# Basic functionality checks (from existing suite, for completeness)
test_cases = [
    Case('chirp', '1mA', '1e-3A'),
    Case('bungler', 'blah 1mA', 'blah 1e-3A'),
    Case('dilute', 'blah 1mA.', 'blah 1e-3A.'),
    Case('pelvis', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('tickle', '-1mA', '-1e-3A'),
    Case('wrangle', 'blah -1mA', 'blah -1e-3A'),
    Case('accessory', 'blah -1mA.', 'blah -1e-3A.'),
    Case('observer', 'blah -1mA blah', 'blah -1e-3A blah'),
    Case('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),
]

# Cases covering different magnitude conversions (large/small)
test_cases.extend([
    # Small magnitude examples
    Case('nano_start', '1e-9m', '1nm'),
    Case('pico_middle', 'A pico value 1e-12C', 'A pC'),
    Case('femto_end', '0.5fC', '0.5fC'), # Already small, no change
    
    # Large magnitude examples
    Case('giga_start', '1e9g', '1G'),
    Case('mega_middle', '1e6M', '1M'),
    Case('tera_end', '1e12T', '1T'),
    
    # Mixed/Complex cases
    Case('mixed_scale', '1e3G and 1e-6m', '1G and 1u'),
    Case('complex_sentence', 'The charge was 1e-6C and the speed was 1e3m/s', 'The charge was 1uC and the speed was 1Km/s'),
    Case('multiple_conversions', '1e3A and 1e-3C', '1KA and 1mA'),
    Case('edge_case_punctuation', '1e3s.', '1Ks.'),
    Case('no_conversion', 'This text has no numbers', 'This text has no numbers'), # Should handle non-matching text
])

# Cases covering units that might be tricky (e.g., non-standard or complex)
test_cases.extend([
    Case('complex_unit_conversion', '1e25s', '1Ys'),
    Case('unit_with_subscript', '1e-18as', '1as'),
    # Test a case where the unit name is not standard, but the conversion still works (if quant_to_eng handles it)
    # Note: The function relies on internal parsing, so we test based on expected behavior.
    Case('unit_conversion_2', '1e-12p', '1p'),
])


def test_all_to_eng_fmt():
    """
    Tests the behavior of all_to_eng_fmt by ensuring that the conversion
    happens correctly and reversibly.
    """
    
    for case in test_cases:
        # Test the direct conversion
        assert case.eng == all_to_eng_fmt(case.flt), f"Mismatch in {case.name}: Input {case.flt} -> Output {all_to_eng_fmt(case.flt)}"
        
        # Test the roundtrip conversion (ensuring all_from_eng_fmt can successfully read the result)
        # This catches cases where the output formatting might be invalid.
        try:
            assert all_from_eng_fmt(case.eng) == case.flt, f"Roundtrip failure in {case.name}: {case.flt} != {all_from_eng_fmt(case.eng)}"
        except ValueError as e:
            pytest.fail(f"Roundtrip failed in {case.name}: {e}")

# Optional: A sanity check for an empty or non-quantity string
def test_edge_cases():
    assert all_to_eng_fmt('') == ''
    assert all_to_eng_fmt('No quantities here.') == 'No quantities here.'
    assert all_to_eng_fmt('123') == '123' # If '123' is not recognized as a quantity representation
