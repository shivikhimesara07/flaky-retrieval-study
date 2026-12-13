import pytest
from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Comprehensive test cases covering various scenarios
test_cases = [
    # Basic conversions
    Case('basic_p_1e-3A', '1mA', '1e-3A'),
    Case('basic_p_1e-6V', '1uV', '1e-6V'),
    Case('basic_p_1e3C', '1kC', '1e3C'),
    Case('basic_p_1e-9F', '1nF', '1e-9F'),

    # Negative numbers
    Case('negative_p_1e-3A', '-1mA', '-1e-3A'),
    Case('negative_p_1e3B', '-1kB', '-1e3B'),

    # Decimals
    Case('decimal_p_1.23e-3A', '1.23mA', '1.23e-3A'),
    Case('decimal_p_-0.5e-6C', '-0.5uC', '-0.5e-6C'),

    # Surrounding text
    Case('text_before_and_after', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('text_with_punctuation_before', 'blah 1mA.', 'blah 1e-3A.'),
    Case('text_with_punctuation_after', 'blah. 1mA', 'blah. 1e-3A'),
    Case('text_only_quantity', '1.5e-6F', '1.5uF'),

    # Multiple quantities
    Case('multiple_quantities', '1e-3A and 2e3V', '1mA and 2kV'),
    Case('multiple_quantities_mixed', '1e-6C, 2e3F', '1uC, 2kF'),

    # No quantities
    Case('no_quantities', 'This is just plain text.', 'This is just plain text.'),

    # Different unit types
    Case('unit_length', '1e-6m', '1uM'),
    Case('unit_pressure', '1.5e5Pa', '150kPa'),
    Case('unit_mass', '2e-3kg', '2g'),
]

names = set()

@pytest.fixture(autouse=True)
def setup_preferences():
    """Ensures testing environment is clean before each test."""
    set_preferences(spacer='', output=None)

def test_text_processing():
    """
    Tests that all_to_eng_fmt correctly converts floating point notation
    to engineering notation while preserving surrounding text.
    """
    for case in test_cases:
        assert case.name not in names
        names.add(case.name)

        # 1. Test forward conversion (float -> eng)
        assert case.eng == all_to_eng_fmt(case.flt), f"Failed forward conversion for case {case.name}: Input '{case.flt}' should be '{case.eng}'"

        # 2. Test round-trip conversion (eng -> float -> eng)
        # This verifies that the replacement is lossless and reversible.
        assert all_from_eng_fmt(case.eng) == case.flt, f"Failed round-trip conversion for case {case.name}: Output '{case.eng}' should convert back to '{case.flt}'"

    names.clear()
