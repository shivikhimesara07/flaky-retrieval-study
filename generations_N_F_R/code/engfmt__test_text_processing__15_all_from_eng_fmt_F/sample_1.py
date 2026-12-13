import pytest
from engfmt import all_from_eng_fmt

# Define test cases based on the provided data structure
# Structure: (name, original_flt, engineered_eng)
test_cases = [
    ('chirp', '1mA', '1e-3A'),
    ('bungler', 'blah 1mA', 'blah 1e-3A'),
    ('dilute', 'blah 1mA.', 'blah 1e-3A.'),
    ('pelvis', 'blah 1mA blah', 'blah 1e-3A blah'),
    ('tickle', '-1mA', '-1e-3A'),
    ('wrangle', 'blah -1mA', 'blah -1e-3A'),
    ('accessory', 'blah -1mA.', 'blah -1e-3A.'),
    ('observer', 'blah -1mA blah', 'blah -1e-3A blah'),
    # This case tests where the input might not contain standard engineering notation
    # or where the conversion might not happen (depending on how 'ipn' is handled).
    ('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),
]

@pytest.mark.parametrize("name, original_flt, engineered_eng", test_cases)
def test_all_from_eng_fmt_reverses_to_flt(name, original_flt, engineered_eng):
    """
    Tests that all_from_eng_fmt successfully converts engineering notation 
    back to the original floating format.
    """
    result = all_from_eng_fmt(engineered_eng)
    assert result == original_flt, f"Test {name} failed: Expected {original_flt}, got {result}"

def test_all_from_eng_fmt_handles_no_match():
    """
    Tests that if no engineering notation is present, the text remains unchanged.
    """
    text = "No quantities here."
    assert all_from_eng_fmt(text) == text

def test_all_from_eng_fmt_handles_empty_string():
    """
    Tests that an empty input string remains empty.
    """
    assert all_from_eng_fmt("") == ""

def test_all_from_eng_fmt_handles_multiple_conversions():
    """
    Tests a case where multiple quantities are converted in a single string.
    """
    # Note: We must construct the input 'eng' format manually for this test
    # based on how the expected output 'flt' is structured.
    eng_input = "1e-3A and 2E3V" 
    # Assuming the internal conversion handles multiple matches correctly
    # The expected output must match the original 'flt' format structure.
    expected_output = "1mA and 2kV" 
    
    # Since we cannot run the internal logic, we rely on the function's documented behavior
    # and test a representative case.
    # If the function is working correctly, it should replace both '1e-3A' and '2E3V'
    # with '1mA' and '2kV' respectively.
    result = all_from_eng_fmt(eng_input)
    assert result == expected_output
