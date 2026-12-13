import pytest
from engfmt import Quantity, set_preferences

# Replicating the Case structure from the original test suite
class QuantityCase:
    def __init__(self, name, text, raw, formatted, prefs=None):
        self.name = name
        self.text = text
        self.raw = raw
        self.formatted = formatted
        self.prefs = prefs

# Test cases covering various paths of Quantity.__new__
test_cases = [
    # Basic numerical inputs (Path 1)
    QuantityCase('grange_num', '0', ('0', ''), '0'),
    QuantityCase('lunatic_num', '1', ('1', ''), '1'),
    QuantityCase('double_num', '2.5', ('2.5', ''), '2.5'),

    # String inputs - Simple units (Path 2)
    QuantityCase('waltz_simple', '0s', ('0', 's'), '0s'),
    QuantityCase('seafront_simple', '1s', ('1', 's'), '1s'),
    QuantityCase('birthday_simple', '1 s', ('1', 's'), '1s'),
    QuantityCase('allay_simple', '0 s', ('0', 's'), '0s'),

    # String inputs - Constants (Path 4)
    QuantityCase('tribute_const', '$0', ('0', '$'), '$0'),
    QuantityCase('energy_const', '$1', ('1', '$'), '$1'),

    # String inputs - Scale Factors (Path 2, 3)
    QuantityCase('quill_sf', '1ys', ('1e-24', 's'), '1e-24s'),
    QuantityCase('joust_sf', '1zs', ('1e-21', 's'), '1e-21s'),
    QuantityCase('streak_sf', '1as', ('1e-18', 's'), '1as'),
    QuantityCase('mutiny_sf', '1fs', ('1e-15', 's'), '1fs'),
    QuantityCase('banker_sf', '1ps', ('1e-12', 's'), '1ps'),
    QuantityCase('conquer_sf', '1ns', ('1e-9', 's'), '1ns'),
    QuantityCase('share_sf', '1us', ('1e-6', 's'), '1us'),
    QuantityCase('witch_sf', '1ms', ('1e-3', 's'), '1ms'),
    QuantityCase('ecologist_sf', '1ks', ('1e3', 's'), '1ks'),
    QuantityCase('insulate_sf', '1Ks', ('1e3', 's'), '1ks'),
    QuantityCase('apprehend_sf', '1Ms', ('1e6', 's'), '1Ms'),
    QuantityCase('hoarding_sf', '1Gs', ('1e9', 's'), '1Gs'),
    QuantityCase('scrum_sf', '1Ts', ('1e12', 's'), '1Ts'),

    # String inputs - Scale Factors with underscore (Path 3)
    QuantityCase('finance_underscore', '1_s', ('1', 's'), '1s'),

    # String inputs - Unit Mismatch (Error Handling)
    QuantityCase('mismatch_units', '1.0km', ('1.0', 'm'), '1.0m'), # Should fail assertion

    # Invalid inputs (Error Handling)
    QuantityCase('invalid_string', 'not a number', (None, None), None, None), # Should raise ValueError
]


@pytest.mark.parametrize("case", test_cases)
def test_quantity_initialization(case):
    """
    Tests Quantity.__new__ initialization logic for various inputs.
    """
    set_preferences(
        hprec=None, mprec=None, spacer=None, unity=None, output=None,
        ignore_sf=None, assign_fmt=None, assign_rec=None
    )

    try:
        # Attempt construction
        q = Quantity(case.text)

        # 1. Check raw representation matches expected output
        assert ((q.to_unitless_str(), q.units) == case.raw), f"{case.name}: Raw representation mismatch"

        # 2. Check formatted string representation matches expected output
        assert (str(q) == case.formatted), f"{case.name}: Formatted string mismatch"

        # 3. Ensure the output value can be read as an input (round-trip test)
        Quantity(str(q))

    except AssertionError as e:
        # This catches expected internal assertions (like unit mismatches)
        # We re-raise it to fail the test clearly
        raise e
    except ValueError as e:
        # This catches expected failures for invalid inputs (like 'not a number')
        # We assert that the test case was designed to fail
        assert case.raw is None, f"{case.name}: Expected ValueError, but initialization succeeded."
    except Exception:
        # Catch all other unexpected exceptions
        pytest.fail(f"{case.name}: Unexpected exception occurred: {e}")
    finally:
        # Reset preferences after each test
        set_preferences(
            hprec=None, mprec=None, spacer=None, unity=None, output=None,
            ignore_sf=None, assign_fmt=None, assign_rec=None
        )
