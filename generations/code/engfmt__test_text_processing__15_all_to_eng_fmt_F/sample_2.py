from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Existing test cases provided in the prompt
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

# New cases to cover more scenarios
test_cases.extend([
    # Basic conversions
    Case('nano', '1uA', '1e-6A'),
    Case('micro', '1kA', '1e3A'),
    Case('mega', '1MW', '1e6W'),
    Case('peta', '1PHz', '1e15Hz'),
    # Different units (like mass or length)
    Case('mass_nano', '1ng', '1e-9g'),
    Case('mass_mega', '1Mg', '1e6g'),
    Case('length_nano', '1nm', '1e-9m'),
    Case('length_peta', '1Pm', '1e15m'),
    # Complex text placement
    Case('start', '1e-3A followed by text', '1e-3A followed by text'),
    Case('middle', 'text before 1e-3A text after', 'text before 1e-3A text after'),
    Case('end', 'text before 1e-3A', 'text before 1e-3A'),
    # Zero/Small numbers
    Case('zero', '0e-3A', '0mA'),
    # Case where no conversion happens
    Case('none', 'No units here', 'No units here'),
])


names = set()

def test_text_processing():
    """Tests the behavior of all_to_eng_fmt by converting and back-converting."""
    set_preferences(spacer='', output=None)
    for case in test_cases:
        # Ensure uniqueness (though unlikely to conflict in a real run)
        assert case.name not in names
        names.add(case.name)
        
        # 1. Test the conversion process (FLT -> ENG)
        assert case.eng == all_to_eng_fmt(case.flt), f"Mismatch in conversion for {case.name}: Expected {case.eng}, got {all_to_eng_fmt(case.flt)}"
        
        # 2. Test round trip consistency (ENG -> FLT -> ENG)
        # This ensures that the transformation is reversible, which is a key requirement
        # for the functions to work together correctly.
        assert all_from_eng_fmt(case.eng) == case.flt, f"Round trip failure for {case.name}: all_from_eng_fmt({case.eng}) != {case.flt}"

def test_empty_input():
    """Test that an empty string remains empty."""
    set_preferences(spacer='', output=None)
    assert all_to_eng_fmt("") == ""

def test_no_units():
    """Test text that contains no recognized floating point notation."""
    set_preferences(spacer='', output=None)
    test_text = "This text has no numbers or units."
    assert all_to_eng_fmt(test_text) == test_text
