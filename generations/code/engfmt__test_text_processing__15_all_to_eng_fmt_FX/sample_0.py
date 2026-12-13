import pytest
from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    """A structure to hold test cases."""
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

test_cases = [
    # Basic Positive Cases (from original example)
    Case('chirp', '1mA', '1e-3A'),
    Case('bungler', 'blah 1mA', 'blah 1e-3A'),
    Case('dilute', 'blah 1mA.', 'blah 1e-3A.'),
    Case('pelvis', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('observer', 'blah -1mA blah', 'blah -1e-3A blah'),
    
    # Negative Cases (from original example)
    Case('tickle', '-1mA', '-1e-3A'),
    Case('wrangle', 'blah -1mA', 'blah -1e-3A'),
    Case('accessory', 'blah -1mA.', 'blah -1e-3A.'),
    
    # Custom Prefixes/Complex Inputs (from original example)
    Case('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),
    
    # Zero/Edge Cases
    Case('zero_flt', '0A', '0e0A'),
    Case('zero_eng', '0A', '0e0A'),

    # Large Numbers (Mega, Giga)
    Case('large_m', '1MG', '1e6G'),
    Case('large_g', '100GA', '1e9A'),
    
    # Very small numbers (pico, nano)
    Case('small_p', '1pA', '1e-12A'),
    Case('small_n', '1nA', '1e-9A'),

    # Different scaling (kilo)
    Case('kilo', '2kA', '2e3A'),

    # Numbers attached to text without spacing (boundary check)
    Case('attached_start', '1mA_suffix', '1e-3A_suffix'),
    Case('attached_end', 'prefix1mA', 'prefix1e-3A'),
    
    # Complex sign combinations
    Case('negative_and_prefix', '-2kA', '-2e3A'),
]

def test_text_processing():
    """Tests the conversion and round-trip integrity of all_to_eng_fmt."""
    set_preferences(spacer='', output=None)
    
    for case in test_cases:
        # 1. Test conversion (float -> engineering)
        converted_eng = all_to_eng_fmt(case.flt)
        assert converted_eng == case.eng, f"Conversion failed for '{case.name}'. Expected {case.eng}, got {converted_eng} from {case.flt}"
        
        # 2. Test round-trip integrity (engineering -> float -> engineering)
        # We ensure that converting the result back to float yields the original float.
        restored_flt = all_from_eng_fmt(case.eng)
        assert restored_flt == case.flt, f"Round trip failed for '{case.name}'. Expected {case.flt}, got {restored_flt} when starting with {case.eng}"
