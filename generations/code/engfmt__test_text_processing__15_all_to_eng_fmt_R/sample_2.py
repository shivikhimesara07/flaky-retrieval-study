from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, flt, expected_eng):
        self.name = name
        self.flt = flt
        self.expected_eng = expected_eng

test_cases = [
    # Basic Conversions
    Case('basic_small', '1e-3A', '1mA'),
    Case('basic_large', '1e3B', '1kB'),
    Case('basic_very_small', '1e-6C', '1uC'),
    Case('basic_very_large', '1e9D', '1GD'),

    # Negative Values
    Case('negative_small', '-1e-3A', '-1mA'),
    Case('negative_large', '-1e3B', '-1kB'),

    # Multiple Transformations
    Case('multiple_units', '1e-3A and 1e9B', '1mA and 1GB'),
    Case('mixed_sequence', '1e3C then 1e-6D', '1kC then 1uD'),

    # Punctuation Handling (ensuring the replacement doesn't corrupt surrounding text)
    Case('punctuation_end', '1e-3A.', '1mA.'),
    Case('punctuation_start', '.1e3B', '.1kB'),
    Case('punctuation_mid', '1e-3A,', '1mA,'),
    Case('punctuation_multiple', '1e3C. 1e-6D!', '1kC. 1uD!'),

    # No Conversion / Edge Cases
    Case('no_conversion', 'Just text here', 'Just text here'),
    Case('no_conversion_empty', '', ''),
    Case('unit_only', 'A', 'A'), # Assuming 'A' is not a recognized floating point notation
    Case('only_number', '1', '1'), # Assuming '1' is not a floating point notation (it needs a unit/exponent)

    # Complex scenario (ensuring reversibility)
    Case('complex_reversibility', '1e-3A and -1e3B', '1mA and -1kB'),
]

names = set()

def test_all_to_eng_fmt():
    """Tests that all_to_eng_fmt correctly converts floating point notation to engineering format."""
    # Set preferences to minimize external dependencies, focusing on the core transformation
    set_preferences(spacer='', output=None)

    for case in test_cases:
        assert case.name not in names
        names.add(case.name)

        # 1. Test the transformation
        result = all_to_eng_fmt(case.flt)
        assert result == case.expected_eng, f"Transformation failed for {case.name}. Expected '{case.expected_eng}', got '{result}'"

        # 2. Test reversibility (ensuring the output is valid input for all_from_eng_fmt)
        try:
            reconstructed_text = all_from_eng_fmt(result)
            assert reconstructed_text == case.flt, f"Reversibility failed for {case.name}. Original '{case.flt}' does not match reconstructed '{reconstructed_text}'"
        except Exception as e:
            raise AssertionError(f"Reversibility check failed for {case.name}. all_from_eng_fmt raised an exception: {e}")
