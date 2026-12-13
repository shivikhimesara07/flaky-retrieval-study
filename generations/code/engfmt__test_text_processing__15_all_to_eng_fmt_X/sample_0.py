from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# --- Existing Test Cases (copied for context and structure) ---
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

# --- New Test Cases ---
test_cases.extend([
    # Multiple quantities in one string
    Case('multiple_quantities', '1mA and 2kV', '1e-3A and 2e3V'),
    # Quantities at boundaries
    Case('start_end', '1kV is great 500e-6W', '1e3V is great 5e-4W'),
    # No change necessary (no matches)
    Case('no_match', 'This string has no numbers.', 'This string has no numbers.'),
    # Zero value
    Case('zero_value', '0A', '0.0A'),
    # Complex negative value with punctuation
    Case('neg_punc', '-5.2e-3C.', '-5.2mC.'),
    # Scientific notation for large numbers
    Case('large_number', '1e6J', '1MJ'),
    # Mixed positive and negative
    Case('mixed_signs', '10e-3V and -2e-3V', '10mV and -2mV'),
    # Value with arbitrary surrounding text
    Case('text_surround', 'The voltage is 3.14e-2V today.', 'The voltage is 31.4mV today.'),
])

names = set()

def test_text_processing():
    # Ensure preferences are set to default/clean state for testing
    set_preferences(spacer='', output=None)
    for case in test_cases:
        assert case.name not in names
        names.add(case.name)
        
        # Test 1: Convert floating-point notation (flt) to engineering format (eng)
        result = all_to_eng_fmt(case.flt)
        assert case.eng == result, f"Conversion failed for case {case.name}. Expected: {case.eng}, Got: {result}"
        
        # Test 2: Verify round trip (Engineering format back to floating point notation)
        # This ensures that the engineering format is reversible and lossless
        round_trip = all_from_eng_fmt(case.eng)
        assert round_trip == case.flt, f"Round trip failed for case {case.name}. Expected: {case.flt}, Got: {round_trip}"
        
    names.clear()
