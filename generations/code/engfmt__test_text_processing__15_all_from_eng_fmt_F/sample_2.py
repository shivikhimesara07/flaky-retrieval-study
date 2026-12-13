from engfmt import all_to_eng_fmt, all_from_eng_fmt, set_preferences

# Reusing and extending the existing test structure
class Case:
    def __init__(self, name, eng, flt):
        self.name = name
        self.eng = eng
        self.flt = flt

# Cases provided in the original source (for comprehensive coverage)
original_test_cases = [
    Case('chirp', '1mA', '1e-3A'),
    Case('bungler', 'blah 1mA', 'blah 1e-3A'),
    Case('dilute', 'blah 1mA.', 'blah 1e-3A.'),
    Case('pelvis', 'blah 1mA blah', 'blah 1e-3A blah'),
    Case('tickle', '-1mA', '-1e-3A'),
    Case('wrangle', 'blah -1mA', 'blah -1e-3A'),
    Case('accessory', 'blah -1mA.', 'blah -1e-3A.'),
    Case('observer', 'blah -1mA blah', 'blah -1e-3A blah'),
    Case('meadow', 'blah ipn_250nA.', 'blah ipn_250nA.'),
]

# New test cases focusing on different scales, formatting, and boundary conditions
new_test_cases = [
    # Basic cases / Zero/Near Zero
    Case('zero_case', '0.5nA', '0.5e-9A'),
    Case('negative_scale', '-10uA', '-10e-6A'),
    Case('large_scale_1', '1Gbit', '1e9A'), # Assuming G scale is handled
    Case('large_scale_2', '2.5Tbyte', '2.5e12A'), # Assuming T scale is handled

    # Multi-occurrence cases
    Case('multiple_sub', '1mA and 2uA', '1e-3A and 2e-6A'),
    Case('multi_at_start', '1uA 2nA', '1e-6A 2e-9A'),
    Case('multi_at_end', '1uA 2nA.', '1e-6A 2e-9A.'),

    # Boundary cases
    Case('start_only', '1uA', '1e-6A'),
    Case('end_only', '1uA.', '1e-6A.'),
    Case('no_change', 'blah 12345 blah', 'blah 12345 blah'), # Number not matching unit format

    # Complex text structures
    Case('embedded_multi', 'This is 1uA and 2nA here.', 'This is 1e-6A and 2e-9A here.'),
    Case('mixed_units', 'A 1uA and a 1nA.', 'A 1e-6A and a 1e-9A.'),
]

# Combining all test cases
all_test_cases = original_test_cases + new_test_cases

names = set()

def test_all_from_eng_fmt_round_trip():
    """
    Tests that all_from_eng_fmt correctly reverses the process of all_to_eng_fmt.
    """
    set_preferences(spacer='', output=None)
    for case in all_test_cases:
        assert case.name not in names
        names.add(case.name)
        
        # 1. Check if the forward conversion was correct
        assert case.eng == all_to_eng_fmt(case.flt), \
            f"Forward conversion failed for {case.name}: {case.eng} != {case.flt}"
        
        # 2. Check the critical round-trip property
        # The result of converting the engineered text back should match the original input.
        assert all_from_eng_fmt(case.eng) == case.flt, \
            f"Round-trip conversion failed for {case.name}: {all_from_eng_fmt(case.eng)} != {case.flt}"

def test_all_from_eng_fmt_basic_conversion():
    """
    Tests specific inputs that are known to be correctly converted.
    (This test provides redundant coverage but ensures the function behaves as expected for known examples.)
    """
    # Test case 1: Simple positive conversion
    assert all_from_eng_fmt('1e-3A') == '1mA'
    
    # Test case 2: Negative conversion
    assert all_from_eng_fmt('-1e-3A') == '-1mA'
    
    # Test case 3: Larger scale conversion
    assert all_from_eng_fmt('1e9A') == '1Gbit'
    
    # Test case 4: Conversion at the start of a string
    assert all_from_eng_fmt('2e-6A blah') == '2uA blah'
    
    # Test case 5: Conversion at the end of a string
    assert all_from_eng_fmt('blah 2e-9A.') == 'blah 2nA.'
