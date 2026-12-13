from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Existing cases from the project
test_cases = [
    # Simple conversions
    Case('chirp', '1mA', '1e-3A'),
    Case('tickle', '-1mA', '-1e-3A'),
    Case('wrangle', 'blah -1mA', 'blah -1e-3A'),

    # Context/Boundary tests (start, middle, end)
    Case('bungler', 'blah 1mA', 'blah 1e-3A'),
    Case('dilute', 'blah 1mA.', 'blah 1e-3A.'),
    Case('pelvis', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('observer', 'blah -1mA blah', 'blah -1e-3A blah'),

    # Complex / Non-standard unit tests (ensuring pass-through)
    Case('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),
]

# New edge cases
test_cases.extend([
    # 1. Empty string
    Case('empty', '', ''),
    # 2. String with no matches
    Case('no_match', 'no engineering notation here', 'no engineering notation here'),
    # 3. Multiple conversions in sequence
    Case('multiple_sequential', '1e-3A2e-3A', '1mA2mA'),
    # 4. Conversion at start and end
    Case('start_and_end', '1e-3A data 2e-3A', '1mA data 2mA'),
    # 5. Conversions with surrounding punctuation
    Case('punctuation_surround', 'text 1e-3A. next 2e-3A!', 'text 1mA. next 2mA!'),
    # 6. Single conversion
    Case('single', '1.2e-3A', '1.2mA'),
])

names = set()

def test_text_processing():
    # Set preferences to ensure consistent behavior for testing
    set_preferences(spacer='', output=None)
    for case in test_cases:
        assert case.name not in names
        names.add(case.name)
        
        # Test the round trip: 
        # 1. Convert float (flt) -> engineering (eng)
        assert case.eng == all_to_eng_fmt(case.flt), f"Failure converting float to engineering for {case.name}"
        
        # 2. Convert engineering (eng) -> float (flt)
        assert all_from_eng_fmt(case.eng) == case.flt, f"Failure converting engineering back to float for {case.name}"
    
    names.clear()
