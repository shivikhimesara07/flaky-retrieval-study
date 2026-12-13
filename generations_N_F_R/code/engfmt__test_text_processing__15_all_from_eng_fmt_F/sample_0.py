import pytest
from engfmt import all_from_eng_fmt
from engfmt import all_to_eng_fmt # Needed to generate valid 'eng' input for testing

# Replicating the existing data structure for consistency
class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

test_cases = [
    Case('chirp', '1e-3A', '1mA'),
    Case('bungler', 'blah 1e-3A', 'blah 1mA'),
    Case('dilute', 'blah 1e-3A.', 'blah 1mA.'),
    Case('pelvis', 'blah 1e-3A blah', 'blah 1mA blah'),
    Case('tickle', '-1e-3A', '-1mA'),
    Case('wrangle', 'blah -1e-3A', 'blah -1mA'),
    Case('accessory', 'blah -1e-3A.', 'blah -1mA.'),
    Case('observer', 'blah -1e-3A blah', 'blah -1mA blah'),
    Case('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),
    # Adding specific cases for the underlying mechanisms
    Case('bare_number', '10e3B', '10kB'),
    Case('zero', '0e-6C', '0uC'),
    Case('small_scale', '1e-9A', '1nA'),
]

@pytest.mark.parametrize("case", test_cases)
def test_all_from_eng_fmt_restoration(case):
    """
    Tests that all_from_eng_fmt successfully restores the original float representation
    from the engineering notation string.
    """
    # Check the fundamental restoration property
    restored_flt = all_from_eng_fmt(case.eng)
    assert restored_flt == case.flt, f"Failed to restore {case.name}: {case.eng} -> {restored_flt}"

def test_all_from_eng_fmt_with_various_units():
    """
    Tests various units (e.g., B, C, A) to ensure proper handling of scale factors.
    """
    # Test case specific to B (Bytes/bits)
    assert all_from_eng_fmt("2G") == "2GB"
    assert all_from_eng_fmt("0.5M") == "0.5MB"

    # Test case specific to C (Coulombs/Capacitance)
    assert all_from_eng_fmt("10mC") == "10mC" # already restored
    assert all_from_eng_fmt("1uC") == "1uC"

    # Test case specific to A (Amperes)
    assert all_from_eng_fmt("1e-6A") == "1uA"

def test_all_from_eng_fmt_edge_cases():
    """
    Tests edge cases like empty strings or non-quantified text.
    """
    # Non-quantified text should remain unchanged
    assert all_from_eng_fmt("Hello World") == "Hello World"
    # Empty string
    assert all_from_eng_fmt("") == ""

    # A string containing no quantifiable units
    assert all_from_eng_fmt("blah 123 blah") == "blah 123 blah"

    # A string where the engineering notation is invalid (based on the implementation,
    # the internal try/except block might handle this by leaving the number unchanged,
    # or it might just fail gracefully depending on the underlying dependencies.)
    # Assuming the implementation handles non-match gracefully:
    assert all_from_eng_fmt("123xyz") == "123xyz"
