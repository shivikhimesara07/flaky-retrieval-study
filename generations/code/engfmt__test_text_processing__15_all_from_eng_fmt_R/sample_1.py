import pytest
from engfmt import all_from_eng_fmt

# Define a structure similar to the existing test suite for clarity
class TestCase:
    def __init__(self, name, input_eng, expected_flt):
        self.name = name
        self.input_eng = input_eng
        self.expected_flt = expected_flt

# Parameterized test cases covering various scenarios
test_cases = [
    # Basic replacements
    TestCase('simple_negative_scale', '1e-3A', '1mA'),
    TestCase('simple_positive_scale', '1e3A', '1kA'),
    TestCase('simple_high_scale', '1e6A', '1MA'),
    TestCase('simple_low_scale', '1e-9A', '1nA'),

    # Context preservation (start of string)
    TestCase('start_with_notation', '1msB starts', '1mSB starts'),

    # Context preservation (middle of string)
    TestCase('notation_in_middle', 'measurement 1Gs is large', 'measurement 1Gs is large'),

    # Context preservation (end of string)
    TestCase('end_with_notation', 'value is 1us', 'value is 1us'),

    # Complex replacements (multiple occurrences)
    TestCase('multiple_replacements', 'A 1nA and 1Gs are present', 'A 1nA and 1Gs are present'),
    TestCase('multiple_mixed_scales', '1e-6A and 1e9A', '1uSA and 1GA'),

    # Handling negative signs
    TestCase('negative_notation', '-1e-3A', '-1mA'),
    TestCase('negative_in_sentence', 'value is -1nA', 'value is -1nA'),

    # No change cases
    TestCase('no_notation', 'This text has no units', 'This text has no units'),
    TestCase('only_text', 'Just words here', 'Just words here'),

    # Edge cases (non-unit characters around the notation)
    TestCase('notation_with_punctuation_before', '1e-3A.', '1mA.'),
    TestCase('notation_with_punctuation_after', 'A.1e6A', 'A.1MA'),
    TestCase('notation_embedded_in_text', 'x1msy', 'x1msy'), # If the regex engine matches embedded numbers/units

    # Test case mirroring the existing suite's functionality
    TestCase('mixed_content_example', 'blah 1mA blah', 'blah 1mA blah'),
]

@pytest.mark.parametrize("case", test_cases)
def test_all_from_eng_fmt_conversion(case):
    """
    Tests that all_from_eng_fmt correctly replaces engineering notation
    while preserving surrounding text and structure.
    """
    result = all_from_eng_fmt(case.input_eng)
    assert result == case.expected_flt, f"Test case {case.name} failed."
