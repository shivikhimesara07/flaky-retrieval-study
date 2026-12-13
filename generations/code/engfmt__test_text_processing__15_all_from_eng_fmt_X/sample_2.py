from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    """Defines a test case for conversion."""
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# These cases represent the round-trip testing (Original -> ENG -> Original)
# They verify that all_from_eng_fmt correctly reverses all_to_eng_fmt.
test_cases = [
    # Basic conversions
    Case('chirp', '1mA', '1e-3A'),
    Case('bungler', 'blah 1mA', 'blah 1e-3A'),
    Case('dilute', 'blah 1mA.', 'blah 1e-3A.'),
    Case('pelvis', 'blah 1mA blah', 'blah 1e-3A blah'),
    
    # Negative numbers
    Case('tickle', '-1mA', '-1e-3A'),
    Case('wrangle', 'blah -1mA', 'blah -1e-3A'),
    Case('accessory', 'blah -1mA.', 'blah -1e-3A.'),
    Case('observer', 'blah -1mA blah', 'blah -1e-3A blah'),
    
    # Complex units (if applicable)
    Case('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),
    
    # Additional edge cases for all_from_eng_fmt
    # 1. No conversion needed
    Case('no_change', 'no numbers here', 'no numbers here'),
    # 2. Multiple conversions
    Case('multiple', '1e-3A and 2e-2B', '1mA and 200uB'),
    # 3. Mixed text and conversions
    Case('mixed_text', 'start 1e-3A middle 2e2B end', 'start 1mA middle 2000B end'),
]

names = set()

def test_round_trip_conversion():
    """
    Tests that converting to engineering format and back yields the original string.
    This specifically validates all_from_eng_fmt.
    """
    set_preferences(spacer='', output=None)
    for case in test_cases:
        assert case.name not in names
        names.add(case.name)
        
        # 1. Forward conversion check (ensures input 'flt' maps correctly to 'eng')
        assert case.eng == all_to_eng_fmt(case.flt), f"Forward conversion failed for {case.name}: {case.flt} -> {case.eng}"
        
        # 2. Reverse conversion check (Primary test for all_from_eng_fmt)
        assert all_from_eng_fmt(case.eng) == case.flt, f"Reverse conversion failed for {case.name}: {case.eng} -> {case.flt}"
        
    names.clear()
