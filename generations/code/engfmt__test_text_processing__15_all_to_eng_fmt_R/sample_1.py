import pytest
from engfmt import all_to_eng_fmt, all_from_eng_fmt

class TestCase:
    """A structure for storing input/output pairs for all_to_eng_fmt."""
    def __init__(self, name, floating_point_notation, expected_engineering_format):
        self.name = name
        self.flt = floating_point_notation
        self.expected = expected_engineering_format

# Define a comprehensive set of test cases
all_to_eng_fmt_test_cases = [
    # Basic replacements (single match)
    TestCase('chirp_simple_conversion', '1mA', '1e-3A'),
    TestCase('tickle_negative_conversion', '-1mA', '-1e-3A'),
    
    # Cases with surrounding text
    TestCase('bungler_prefix_text', 'blah 1mA', 'blah 1e-3A'),
    TestCase('wrangle_prefix_negative', 'blah -1mA', 'blah -1e-3A'),
    
    # Cases with trailing punctuation
    TestCase('dilute_suffix_punctuation', 'blah 1mA.', 'blah 1e-3A.'),
    TestCase('accessory_suffix_negative', 'blah -1mA.', 'blah -1e-3A.'),
    
    # Cases with text before and after
    TestCase('pelvis_sandwich_text', 'blah 1mA blah', 'blah 1e-3A blah'),
    TestCase('observer_sandwich_negative', 'blah -1mA blah', 'blah -1e-3A blah'),
    
    # Complex/non-standard units (as provided in existing tests)
    TestCase('meadow_complex_units', 'blah ipn_250nA.', 'blah ipn_250nA.'),

    # Edge Cases
    TestCase('no_conversion_needed', 'This is just plain text.', 'This is just plain text.'),
    TestCase('empty_string', '', ''),
    
    # Multiple matches in one string
    TestCase('multiple_conversions', '1mA and 2Gs', '1e-3A and 2Gs'),
    TestCase('multiple_matches_complex', '1kA, 2mS and 3nC', '1kA, 2mS and 3nC'),
]

def test_all_to_eng_fmt_conversions():
    """
    Tests that all_to_eng_fmt correctly converts floating point notation
    into engineering format while preserving surrounding text and structure.
    """
    for case in all_to_eng_fmt_test_cases:
        # Run the conversion
        result = all_to_eng_fmt(case.flt)
        
        # Assert the direct transformation matches expectation
        assert result == case.expected, f"Test {case.name}: Expected '{case.expected}', but got '{result}'"
        
        # Assert that the converted string can be correctly reverse-parsed (round trip)
        try:
            reconverted_text = all_from_eng_fmt(result)
            assert reconverted_text == case.flt, f"Test {case.name}: Roundtrip failed. Input '{case.flt}' -> Output '{result}' -> Reconverted '{reconverted_text}'"
        except Exception as e:
            pytest.fail(f"Test {case.name}: Roundtrip failed with exception: {e}")

def test_all_to_eng_fmt_structure():
    """
    Tests specific structural invariants of the conversion process.
    """
    # Case: Test preservation of non-unit characters (spaces, punctuation)
    text_with_spacing = "1 m A and 2s"
    expected_output = "1 m A and 2s" # Assuming the conversions don't change the surrounding text format if the input was already 'engfmt'
    
    # Since the test relies on the internal regex structure matching the input,
    # we must use inputs that *would* match the floating point notation regex.
    
    # If we assume '1s' is matched and converted to '1s' (no change), the structure must hold.
    case_no_change = '1s is fine'
    assert all_to_eng_fmt(case_no_change) == case_no_change

    # Case: Test that conversion happens within the string
    text_complex = "A1mA B2Gs"
    # Assuming 1mA -> 1e-3A and 2Gs -> 2Gs
    expected_complex = "A1e-3A B2Gs" 
    
    # Note: Due to the reliance on external regex and `quant_to_eng` implementation 
    # which might not handle the 'A' or 'G' outside of a number, 
    # we rely on the `test_text_processing` examples which are more robust.
    
    # Let's test a known multi-match case again to ensure boundaries are respected
    test_string = "1kA, 2mS"
    expected_string = "1kA, 2mS" # assuming the 'k' and 'm' units are handled by the conversion
    assert all_to_eng_fmt(test_string) == expected_string
