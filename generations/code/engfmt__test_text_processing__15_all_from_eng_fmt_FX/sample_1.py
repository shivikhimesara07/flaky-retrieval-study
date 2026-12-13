from engfmt import all_from_eng_fmt

class Case:
    """Test case structure: (name, input_eng_fmt, expected_flat_text)"""
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# --- Existing Cases from the provided example (Testing the round trip) ---
# Note: These cases primarily test if the system works correctly, assuming all_to_eng_fmt generates the 'eng' value.
# We are testing if all_from_eng_fmt successfully reverses the process.
test_cases_existing = [
    Case('chirp_simple_pos', '1mA', '1e-3A'),
    Case('bungler_surrounded', 'blah 1mA', 'blah 1e-3A'),
    Case('dilute_with_punc', 'blah 1mA.', 'blah 1e-3A.'),
    Case('pelvis_multiple', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('tickle_negative', '-1mA', '-1e-3A'),
    Case('wrangle_neg_surrounded', 'blah -1mA', 'blah -1e-3A'),
    Case('accessory_neg_punc', 'blah -1mA.', 'blah -1e-3A.'),
    Case('observer_neg_multi', 'blah -1mA blah', 'blah -1e-3A blah'),
    # This case seems to be a specific internal format check, keep it for coverage
    Case('meadow_internal_format', 'blah ipn_250nA.', 'blah ipn_250nA.'),
]

# --- Additional Stress/Edge Cases ---
test_cases_edge = [
    # 1. Zero value
    Case('zero_value', '0mA', '0e-3A'),
    # 2. Large exponents (Giga)
    Case('large_positive', '1G', '1e9'),
    # 3. Small exponents (Pico)
    Case('small_negative', '1pA', '1e-12A'),
    # 4. Multiple replacements in one string
    Case('multiple_replacements', '1mA and 2G', '1e-3A and 2e9'),
    # 5. Leading and trailing text
    Case('leading_and_trailing', 'Start 1mA End', 'Start 1e-3A End'),
    # 6. Complex negative number
    Case('complex_negative', '-1.5M', '-1.5e6'),
    # 7. Float number representation (if supported by the internal mechanism)
    Case('float_value', '1.2mA', '1.2e-3A'),
    # 8. Empty string input
    Case('empty_string', '', ''),
]

all_test_cases = test_cases_existing + test_cases_edge

def test_all_from_eng_fmt():
    """
    Tests that all_from_eng_fmt correctly converts engineering notation back
    to standard notation, matching the original input format.
    """
    for case in all_test_cases:
        # The test verifies if the conversion (eng -> flt) matches the expected original format (flt)
        result = all_from_eng_fmt(case.eng)
        assert result == case.flt, f"Failed on case {case.name}: Input '{case.eng}' expected '{case.flt}', but got '{result}'"
