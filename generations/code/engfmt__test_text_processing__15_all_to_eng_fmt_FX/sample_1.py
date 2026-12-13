import pytest
from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Test cases derived from the provided examples
test_cases = [
    # Basic conversions
    Case('chirp', '1mA', '1e-3A'),
    Case('tickle', '-1mA', '-1e-3A'),
    Case('wrangle', 'blah -1mA', 'blah -1e-3A'),

    # Surrounded by text
    Case('bungler', 'blah 1mA', 'blah 1e-3A'),
    Case('pelvis', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('observer', 'blah -1mA blah', 'blah -1e-3A blah'),

    # Surrounded by punctuation
    Case('dilute', 'blah 1mA.', 'blah 1e-3A.'),
    Case('accessory', 'blah -1mA.', 'blah -1e-3A.'),

    # Edge case (non-convertible/passthrough)
    Case('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),
]

@pytest.fixture(autouse=True)
def setup_preferences():
    """Ensures a clean state for all tests."""
    set_preferences(spacer='', output=None)
    yield
    # Cleanup after the test run (optional, but good practice)
    # No explicit cleanup needed here as set_preferences handles state management

@pytest.mark.parametrize("case", test_cases)
def test_all_to_eng_fmt_conversions(case):
    """
    Tests the conversion from floating-point notation to engineering format.
    Verifies both the forward conversion and the round-trip conversion.
    """
    # 1. Check the forward conversion
    # all_to_eng_fmt(flt) should equal eng
    assert case.eng == all_to_eng_fmt(case.flt), f"Failed conversion for {case.name}: {case.flt} -> {case.eng}"

    # 2. Check the round-trip conversion
    # all_from_eng_fmt(eng) should equal flt
    assert all_from_eng_fmt(case.eng) == case.flt, f"Failed round-trip for {case.name}: {case.eng} -> {case.flt}"

def test_all_to_eng_fmt_no_match():
    """Tests that if no floating point notation is present, the text is returned unchanged."""
    text = "This is just plain text."
    assert all_to_eng_fmt(text) == text

def test_all_to_eng_fmt_multiple_matches():
    """Tests handling multiple quantities in one string."""
    flt_text = "Value A: 1e-3A, Value B: 2e3B"
    # 1e-3A -> 1mA
    # 2e3B -> 2000B
    expected_eng = "Value A: 1mA, Value B: 2000B"
    assert all_to_eng_fmt(flt_text) == expected_eng

def test_all_to_eng_fmt_empty_string():
    """Tests handling an empty input string."""
    assert all_to_eng_fmt("") == ""
