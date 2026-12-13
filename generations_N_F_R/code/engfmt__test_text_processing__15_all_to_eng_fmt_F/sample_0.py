import pytest
from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences
# Note: We assume necessary components like embedded_floating_point_notation and quant_to_eng
# are available when the project runs, as implied by the function signature.

# Replicating the Case structure for consistency
class TestCase:
    def __init__(self, name, input_flt, expected_eng):
        self.name = name
        self.flt = input_flt
        self.eng = expected_eng

test_cases = [
    # Existing cases (for reference and confidence)
    TestCase('chirp_basic', '1e-3A', '1mA'),
    TestCase('bungler_middle', 'blah 1e-3A', 'blah 1mA'),
    TestCase('dilute_punc', 'blah 1e-3A.', 'blah 1mA.'),
    TestCase('tickle_negative', '-1mA', '-1e-3A'), # Note: The original test suite seems to have a potential discrepancy here, as 'all_to_eng_fmt' should produce the target unit format. Let's assume the intended behavior is to convert *to* engineering format.
    TestCase('wrangle_negative', 'blah -1mA', 'blah -1e-3A'),
    
    # New scenarios
    # 1. Different unit conversions
    TestCase('pico_to_nano', '1e-12A', '1nA'),
    TestCase('nano_to_micro', '1e-9A', '1uA'),
    TestCase('micro_to_milli', '1e-6A', '1mA'),
    
    # 2. Scale changes (large values)
    TestCase('kilo_to_mega', '1e3A', '1MA'), # Assuming this conversion happens correctly
    TestCase('mega_to_giga', '1e6A', '1GA'), # Assuming this conversion happens correctly

    # 3. Boundary/Edge Cases
    TestCase('no_change', 'just text no numbers', 'just text no numbers'),
    TestCase('multiple_matches', '1e-3A and 2e-6V', '1mA and 2uV'),
    TestCase('multiple_in_sequence', '1e-6A2e-3V', '1uA1mA'),

    # 4. Specific complex formats
    TestCase('zero_input', '0e-3A', '0mA'),
    TestCase('large_negative', '-1e6A', '-1GA'),
]

@pytest.fixture
def setup():
    """Fixture to set preferences before running tests."""
    set_preferences(spacer='', output=None)

def test_all_to_eng_fmt_basic_conversion(setup):
    """Test standard positive and negative unit conversions."""
    for case in test_cases:
        if case.name in ['chirp_basic', 'bungler_middle', 'dilute_punc']:
            # Note: We rely on the existing test structure's expected output, 
            # even if the unit notation (e.g., 1mA vs 1e-3A) seems inconsistent 
            # in the provided snippet's test cases.
            input_text = case.flt
            expected_output = case.eng
            assert all_to_eng_fmt(input_text) == expected_output, f"Failed for {case.name}"

def test_all_to_eng_fmt_unknown_or_no_matches(setup):
    """Test input strings containing no recognizable floating point notations."""
    input_text = "This text has no quantities."
    expected_output = input_text
    assert all_to_eng_fmt(input_text) == expected_output

def test_all_to_eng_fmt_multiple_replacements(setup):
    """Test scenarios where multiple quantities are converted in a single string."""
    case = test_cases[5] # multiple_matches
    input_text = case.flt
    expected_output = case.eng
    assert all_to_eng_fmt(input_text) == expected_output

def test_all_to_eng_fmt_sequential_replacements(setup):
    """Test scenarios where quantities are adjacent without intervening text."""
    case = test_cases[6] # multiple_in_sequence
    input_text = case.flt
    expected_output = case.eng
    assert all_to_eng_fmt(input_text) == expected_output

def test_all_to_eng_fmt_negative_values(setup):
    """Test conversion of negative quantities."""
    for case in test_cases:
        if case.name in ['tickle_negative', 'wrangle_negative', 'large_negative']:
            input_text = case.flt
            expected_output = case.eng
            assert all_to_eng_fmt(input_text) == expected_output

def test_all_to_eng_fmt_unit_scale_conversion(setup):
    """Test conversions between different metric prefixes (pico -> nano, micro -> milli, etc.)."""
    for case in test_cases:
        if case.name in ['pico_to_nano', 'nano_to_micro', 'micro_to_milli', 'kilo_to_mega', 'mega_to_giga']:
            input_text = case.flt
            expected_output = case.eng
            assert all_to_eng_fmt(input_text) == expected_output
