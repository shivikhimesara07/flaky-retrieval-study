import pytest
from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Expanding the existing test cases
test_cases = [
    # Existing cases
    Case('chirp', '1mA', '1e-3A'),
    Case('bungler', 'blah 1mA', 'blah 1e-3A'),
    Case('dilute', 'blah 1mA.', 'blah 1e-3A.'),
    Case('pelvis', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('tickle', '-1mA', '-1e-3A'),
    Case('wrangle', 'blah -1mA', 'blah -1e-3A'),
    Case('accessory', 'blah -1mA.', 'blah -1e-3A.'),
    Case('observer', 'blah -1mA blah', 'blah -1e-3A blah'),
    Case('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),

    # New cases for different scales and signs
    Case('micro_scale', '1uA', '1e-6A'),
    Case('milli_scale', '100mA', '1e-1A'),
    Case('kilo_scale', '1kA', '1e3A'),
    Case('mega_scale', '1MA', '1e6A'),
    Case('giga_scale', '1GA', '1e9A'),

    # Cases with different numerical values
    Case('small_number', '0.5uA', '5e-4A'),
    Case('large_number', '2.5kA', '2.5e3A'),
    Case('mixed_context', '10e-3A and 2e3A', '10e-3A and 2e3A'),

    # Cases testing robustness (e.g., near zero or exact power of 10)
    Case('exact_power_of_10', '1kA', '1e3A'),
    Case('negative_large', 'blah -1e3A', 'blah -1kA'),
    Case('scientific_notation_zero', '0e-3A', '0A'), # Should result in 0A if conversion is perfect
]

names = set()

def test_all_to_eng_fmt_standard_conversion():
    """Tests that floating point notation is correctly converted to engineering format."""
    # Set preferences to minimize side effects during testing
    set_preferences(spacer='', output=None)

    for case in test_cases:
        # Ensure uniqueness for clearer pytest failure messages
        assert case.name not in names
        names.add(case.name)

        # 1. Check the forward conversion (flt -> eng)
        converted_text = all_to_eng_fmt(case.flt)
        assert case.eng == converted_text, f"Input: {case.flt}, Expected Eng: {case.eng}, Got: {converted_text}"

        # 2. Check the round-trip conversion (eng -> flt)
        # This ensures the conversion was reversible and accurate
        reverted_text = all_from_eng_fmt(case.eng)
        assert reverted_text == case.flt, f"Input: {case.flt}, Eng: {case.eng}, Roundtrip failed. Got: {reverted_text}"

def test_all_to_eng_fmt_no_change():
    """Tests that text without floating point notation remains unchanged."""
    set_preferences(spacer='', output=None)
    text = "This is normal text with numbers 123 and 456."
    assert all_to_eng_fmt(text) == text

def test_all_to_eng_fmt_multiple_occurrences():
    """Tests handling multiple conversions in a single string."""
    set_preferences(spacer='', output=None)
    input_text = "A 1e-3A and another 2e3A example."
    expected_output = "A 1mA and another 2kA example."
    assert all_to_eng_fmt(input_text) == expected_output
