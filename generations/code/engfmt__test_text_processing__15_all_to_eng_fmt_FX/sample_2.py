from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

test_cases = [
    # Basic conversions
    Case('basic_micro', '1mA', '1e-3A'),
    Case('basic_nano', '1nA', '1e-9A'),
    Case('basic_kilo', '1kA', '1e3A'),
    Case('basic_mega', '1MA', '1e6A'),
    
    # Negative conversions
    Case('negative_micro', '-1mA', '-1e-3A'),
    Case('negative_kilo', '-1kA', '-1e3A'),

    # Conversions involving text
    Case('embedded_start', 'blah 1mA', 'blah 1e-3A'),
    Case('embedded_end', '1mA blah', '1e-3A blah'),
    Case('embedded_both', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('embedded_start_negative', 'blah -1mA', 'blah -1e-3A'),
    
    # Punctuation handling
    Case('punctuation_dot', 'blah 1mA.', 'blah 1e-3A.'),
    Case('punctuation_comma', 'blah 1kA,', 'blah 1e3A,'),
    
    # Multiple conversions in one string
    Case('multiple_conversions', 'A is 1mA and B is 2kA.', 'A is 1e-3A and B is 2e3A.'),
    Case('multiple_mixed', 'The values are 1e-6V, 5e3W, and 2e-9C.', 'The values are 1uV, 5kW, and 2nC.'),
    
    # No conversion needed (sanity check)
    Case('no_conversion', 'This is just regular text.', 'This is just regular text.'),
    
    # Complex/Edge cases
    Case('large_exponents', 'Mass is 1e9g', 'Mass is 1Tg'),
    Case('small_exponents', 'Charge is 1e-12C', 'Charge is 1pC'), # pico
]

names = set()

def test_text_processing():
    set_preferences(spacer='', output=None)
    for case in test_cases:
        assert case.name not in names
        names.add(case.name)
        
        # 1. Check conversion from floating point (flt) to engineering (eng)
        assert case.eng == all_to_eng_fmt(case.flt), f"Conversion failed for {case.name}: Input '{case.flt}' != Output '{case.eng}'"
        
        # 2. Check round trip: engineering (eng) back to floating point (flt)
        # This ensures the resulting engineering format is reversible
        assert all_from_eng_fmt(case.eng) == case.flt, f"Roundtrip failed for {case.name}: Original '{case.flt}' != Roundtrip '{all_from_eng_fmt(case.eng)}'"
    
    names.clear()
