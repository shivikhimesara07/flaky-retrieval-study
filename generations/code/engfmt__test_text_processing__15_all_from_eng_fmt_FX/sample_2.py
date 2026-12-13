from engfmt import all_from_eng_fmt, set_preferences

class Case:
    """
    Test case structure:
    name: Identifier
    eng: Engineering format input
    flt: Flat/Standard format expected output
    """
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Test cases for all_from_eng_fmt (Engineering -> Flat)
test_cases = [
    # Basic conversions
    Case('simple_m_to_mA', '1e-3A', '1mA'),
    Case('simple_u_to_uA', '1e-6A', '1uA'),
    Case('simple_k_to_kA', '1e3A', '1kA'),
    Case('simple_M_to_MA', '1e6A', '1MA'),
    Case('simple_p_to_pA', '1e-12A', '1pA'),

    # Negative values
    Case('negative_m_to_mA', '-1e-3A', '-1mA'),
    Case('negative_M_to_MA', '-1e6A', '-1MA'),
    Case('negative_p_to_pA', '-1e-12A', '-1pA'),

    # Values near 1 (should convert to the same value if already standard or nearly so)
    Case('unit_value', '1A', '1A'),
    Case('zero_value', '0A', '0A'),
    Case('small_value', '1e-9A', '1nA'), # Testing a common unit conversion

    # Text surrounding the quantity
    Case('leading_text', 'blah 1e-3A', 'blah 1mA'),
    Case('trailing_text', '1e-3A blah', '1mA blah'),
    Case('both_sides', 'blah 1e-3A blah', 'blah 1mA blah'),

    # Punctuation handling
    Case('trailing_dot', 'blah 1e-3A.', 'blah 1mA.'),
    Case('preceding_dot', 'blah.1e-3A', 'blah.1mA'),
    Case('multiple_dots', 'blah 1e-3A..', 'blah 1mA..'),
    
    # Complex/mixed formatting (though the function assumes simple units)
    Case('multiple_conversions', '1e-3A and 2e-6B', '1mA and 2uB'),
    
    # Edge cases
    Case('very_small', '1e-15A', '1fA'), # Testing femto prefix
    Case('very_large', '1e15A', '1PA'), # Testing peta prefix
]

def test_text_processing_from_eng_fmt():
    """
    Tests that all_from_eng_fmt correctly converts engineering notation
    back to flat/standard notation.
    """
    # Ensure preferences are set for stable testing, mirroring the project standard
    set_preferences(spacer='', output=None)

    for case in test_cases:
        # The function under test is all_from_eng_fmt
        result = all_from_eng_fmt(case.eng)
        
        # Assert that the result matches the expected flat format
        assert result == case.flt, f"Test failed for {case.name}. Input: '{case.eng}', Expected: '{case.flt}', Got: '{result}'"

    # Cleanup (as done in the original project example)
    set_preferences(spacer='', output=None)
