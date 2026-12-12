from engfmt import all_from_eng_fmt, set_preferences

class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Test cases for all_from_eng_fmt (Engineering -> Floating/Standard)
test_cases = [
    # Basic negative values
    Case('negative_mA', '1e-3A', '1mA'),
    Case('negative_uV', '-5e-6V', '-5uV'),
    Case('negative_kW', '-2e3W', '-2kW'),
    
    # Positive values
    Case('positive_mA', '1e-3A', '1mA'),
    Case('positive_kHz', '5e3Hz', '5kHz'),
    Case('positive_MW', '1e6W', '1MW'),
    Case('positive_nF', '2.5e-9F', '2.5nF'),
    
    # Numbers requiring floating point representation
    Case('float_uA', '1.23e-6A', '1.23uA'),
    Case('float_kG', '0.5e3G', '500G'),
    
    # Mixed text
    Case('mixed_text_start', '1e-3A this is text', '1mA this is text'),
    Case('mixed_text_middle', 'text 5e3W text', 'text 5kW text'),
    Case('mixed_text_end', 'text end 2e-6V', 'text end 2uV'),
    Case('mixed_text_multiple', '1e-3A and 2e3W', '1mA and 2kW'),
    
    # Edge cases
    Case('no_change', 'No quantities here', 'No quantities here'),
    Case('zero_quantity', '0e-3V', '0V'),
    Case('only_quantity', '1e3A', '1kA'),
]

names = set()

def test_text_processing():
    """Tests that engineering format strings convert back correctly."""
    # Ensure no global preferences interfere with the test
    set_preferences(spacer='', output=None)
    
    for case in test_cases:
        # Check for uniqueness/tracking
        assert case.name not in names
        names.add(case.name)
        
        # Assert that converting the engineering format results in the expected floating/standard format
        result = all_from_eng_fmt(case.eng)
        assert result == case.flt, f"Failed case {case.name}: Input '{case.eng}', Expected '{case.flt}', Got '{result}'"
    
    names.clear()
