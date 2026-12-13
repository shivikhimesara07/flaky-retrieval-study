from engfmt import all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Test cases focusing specifically on all_from_eng_fmt behavior
test_cases_from_eng = [
    # Basic conversions
    Case('basic_mA', '1e-3A', '1mA'),
    Case('basic_G', '1e9V', '1GV'),
    Case('basic_uA', '1e-6A', '1uA'),
    Case('basic_mF', '1e3F', '1MF'),

    # Negative numbers
    Case('negative_mA', '-1e-3mA', '-1mA'),
    Case('negative_GV', '-2e9GV', '-2G_V'), # Assuming 'GV' might handle complex scaling
    Case('negative_pF', '-5e-12pF', '-5pF'),

    # Conversions within text
    Case('multiple_conversions', '1e-3A and 2e3V', '1mA and 2GV'),
    Case('multiple_conversions_complex', '1e-6uF and -3e3B', '1uF and -3MB'),

    # Mixed text scenarios (start, middle, end)
    Case('start_conversion', '1e3A test', '1GA test'),
    Case('end_conversion', 'test 2e-3A', 'test 2mA'),
    Case('middle_conversion', 'test 1e6mB test', 'test 1MB test'),

    # Punctuation and surrounding characters
    Case('with_punctuation_start', '1e-3A.', '1mA.'),
    Case('with_punctuation_end', 'blah. 2e9V', 'blah. 2GV'),
    Case('with_punctuation_middle', 'test, 1e-6uC, ok', 'test, 1uC, ok'),

    # Floating point and fractions
    Case('float_conversion', '1.23e-9F', '1.23nF'),
    Case('float_conversion_large', '9.87e3mB', '9.87MB'),

    # Edge cases
    Case('zero_value', '0e-3A', '0mA'),
    Case('no_conversion', 'blah blah text', 'blah blah text'),
]

def test_text_processing_all_from_eng_fmt():
    """
    Tests all_from_eng_fmt by converting engineering format (eng) back to standard format (flt).
    """
    # Set preferences to ensure clean, predictable conversion
    set_preferences(spacer='', output=None)

    for case in test_cases_from_eng:
        # The assertion checks if converting the engineering notation back
        # results in the original standard format.
        assert all_from_eng_fmt(case.eng) == case.flt, f"Test failed for {case.name}: Expected '{case.flt}', but got '{all_from_eng_fmt(case.eng)}'"
