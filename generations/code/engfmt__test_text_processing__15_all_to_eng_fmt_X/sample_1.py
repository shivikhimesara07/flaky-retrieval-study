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

# New comprehensive test cases
new_test_cases = [
    # Edge cases: Zero
    Case('zero_value', '0A', '0e0A'),

    # Large numbers (high prefixes)
    Case('large_kilo', '1kA', '1000A'),
    Case('large_mega', '1MA', '1e6A'),
    Case('large_giga', '1GA', '1e9A'),

    # Very small numbers (deep prefixes)
    Case('very_small_nano', '1nA', '1e-9A'),
    Case('very_small_pico', '1pA', '1e-12A'),
    Case('very_small_femto', '1fA', '1e-15A'),

    # Combinations and boundaries
    Case('boundary_limit', '100mA', '100e-3A'), # Should stay as mA or convert based on implementation
    Case('just_over_boundary', '1000.1A', '1.001kA'),
    Case('just_under_boundary', '999.9A', '999.9A'), # If conversion requires exact powers of 1000

    # Negative numbers with prefixes
    Case('negative_giga', '-1GA', '-1e9A'),
    Case('negative_milli', '-50mA', '-50e-3A'),

    # Text with multiple matches
    Case('multiple_matches', 'Val1 1e-3A and Val2 1000A.', 'Val1 1mA and Val2 1kA.'),

    # Text with no matches
    Case('no_matches', 'This text has no numbers.', 'This text has no numbers.'),

    # Floats requiring specific handling (e.g., fractional parts)
    Case('fractional_input', '0.5e-3A', '0.5mA'),
    Case('fractional_output', '0.5mA', '0.5e-3A'),
]

# Combine all test cases
all_test_cases = test_cases + new_test_cases

names = set()

def test_text_processing():
    """
    Runs all conversions to engineering format and verifies the round trip.
    """
    set_preferences(spacer='', output=None)
    for case in all_test_cases:
        assert case.name not in names
        names.add(case.name)

        # Test 1: Conversion from floating point notation (flt) to engineering (eng)
        assert case.eng == all_to_eng_fmt(case.flt), f"Conversion failed for {case.name}: Input '{case.flt}' expected '{case.eng}', got '{all_to_eng_fmt(case.flt)}'"

        # Test 2: Round-trip check (Engineering format back to floating point notation)
        # This ensures the conversion is lossless (or within expected rounding)
        round_trip = all_from_eng_fmt(case.eng)
        # Note: Due to floating point representation, we might need fuzzy comparison, 
        # but based on the project style, exact string comparison is likely intended.
        assert round_trip == case.flt, f"Round-trip failed for {case.name}: Expected '{case.flt}', got '{round_trip}'"

    names.clear()
