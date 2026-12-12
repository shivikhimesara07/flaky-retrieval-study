import pytest
import copy
from typing import Any

# --- Mocks for required external components ---
# In a real project, these would be imported from ljson.
# We define them here to make the test self-contained and runnable.

class MockDatatypes:
    """A mock base class to simulate the generic 'datatypes' used in ljson."""
    pass

class MockInt(MockDatatypes):
    """Mock type representing an integer."""
    pass

class MockStr(MockDatatypes):
    """Mock type representing a string."""
    pass

class MockFloat(MockDatatypes):
    """Mock type representing a float."""
    pass

# Global mocks used by the function under test
MOCK_DATATYPES = MockDatatypes()
MOCK_INT_TYPE = MockInt()
MOCK_STR_TYPE = MockStr()
MOCK_FLOAT_TYPE = MockFloat()

# This mock structure simulates python_datatype_by_name
MOCK_PYTHON_DATATYPE_BY_NAME = {
    "int": MOCK_INT_TYPE,
    "str": MOCK_STR_TYPE,
    "float": MOCK_FLOAT_TYPE,
}

# --- Function Under Test Setup ---

class Header:
    """
    Replication of the Header class structure for testing.
    The function check_data relies heavily on global/module context
    (datatypes and python_datatype_by_name) which we must simulate.
    """
    def __init__(self, descriptor):
        self.descriptor = copy.deepcopy(descriptor)
        if "__type__" in self.descriptor:
            del self.descriptor["__type__"]

    def check_data(self, key, value):
        """
        Typecheck the given key value pair (The function under test).
        """
        # Check 1: Key existence
        if (not key in self.descriptor):
            raise KeyError("Unknown key: {}".format(repr(key)))

        # Check 2: Generic datatypes check (Requires MOCK_DATATYPES)
        # Note: In the original code, 'datatypes' was assumed to be a class/base
        # from which all valid values inherit. We simulate this check.
        if (not isinstance(value, MOCK_DATATYPES)):
            return False

        # Check 3: Type is None (No specific type requirement)
        if (self.descriptor[key]["type"] is None):
            return True

        # Check 4: Specific type match (Requires MOCK_PYTHON_DATATYPE_BY_NAME)
        required_type_name = self.descriptor[key]["type"]
        if required_type_name in MOCK_PYTHON_DATATYPE_BY_NAME:
            expected_type = MOCK_PYTHON_DATATYPE_BY_NAME[required_type_name]
            if isinstance(value, expected_type):
                return True

        # Final failure case
        return False

# --- Test Cases ---

def setup_header(descriptor):
    """Helper to initialize the Header object."""
    return Header(descriptor)

def test_check_data_key_not_found_raises_keyerror():
    """
    Tests the scenario where the provided key does not exist in the header descriptor.
    This must raise KeyError.
    """
    # Setup: A header with known keys ('name', 'age')
    descriptor = {
        "name": {"type": "str"},
        "age": {"type": "int"}
    }
    header = setup_header(descriptor)

    # Test with an unknown key
    with pytest.raises(KeyError, match="Unknown key: 'unknown_field'"):
        header.check_data("unknown_field", 100)

def test_check_data_value_fails_generic_datatype_check():
    """
    Tests the scenario where the value does not inherit from the base 'datatypes'
    (simulated by MOCK_DATATYPES), causing an early False return.
    """
    # Setup: A valid field 'name'
    descriptor = {"name": {"type": "str"}}
    header = setup_header(descriptor)

    # Test with a non-datatype value (e.g., an arbitrary object that is not MockDatatypes)
    # We must use an object that doesn't inherit from MockDatatypes
    class FakeObject:
        pass
    
    fake_value = FakeObject()
    
    # Check 2 logic: if(not isinstance(value, datatypes)): return False
    assert header.check_data("name", fake_value) is False

def test_check_data_no_type_specified_passes():
    """
    Tests the case where the descriptor entry for the key has type: None.
    If no type is specified, the check should pass (return True).
    """
    # Setup: 'age' has no type specified
    descriptor = {"age": {"type": None}}
    header = setup_header(descriptor)
    
    # We use a valid datatype (MockInt) to ensure we pass the generic check (Check 2)
    value = MOCK_INT_TYPE()

    # Check 3 logic: if(self.descriptor[key]["type"] == None): return True
    assert header.check_data("age", value) is True

def test_check_data_value_matches_specific_type_passes():
    """
    Tests the primary success path: the value matches the type defined in the descriptor.
    """
    # Setup: 'name' must be 'str'
    descriptor = {"name": {"type": "str"}}
    header = setup_header(descriptor)
    
    # Value matches the required type
    value = MOCK_STR_TYPE()

    # Check 4 logic: isinstance(value, expected_type)
    assert header.check_data("name", value) is True

def test_check_data_value_does_not_match_specific_type_fails():
    """
    Tests the failure path: the value is a valid datatype, but not the specific type
    required by the descriptor.
    """
    # Setup: 'name' must be 'str'
    descriptor = {"name": {"type": "str"}}
    header = setup_header(descriptor)
    
    # Value is a different valid datatype (MockInt)
    value = MOCK_INT_TYPE()

    # Check 4 logic fails, leading to the final return False
    assert header.check_data("name", value) is False

def test_check_data_complex_match_success():
    """
    Tests a successful match where the type is 'float'.
    """
    # Setup: 'price' must be 'float'
    descriptor = {"price": {"type": "float"}}
    header = setup_header(descriptor)
    
    # Value matches the required type
    value = MOCK_FLOAT_TYPE()
    
    assert header.check_data("price", value) is True

def test_check_data_edge_case_multiple_checks():
    """
    Tests a flow where the generic type check (Check 2) and the specific type check (Check 4)
    both pass, ensuring the function returns True correctly.
    """
    # Setup: 'count' must be 'int'
    descriptor = {"count": {"type": "int"}}
    header = setup_header(descriptor)
    
    # Value matches the required type
    value = MOCK_INT_TYPE()
    
    # Check 2 passes, Check 3 fails, Check 4 passes -> True
    assert header.check_data("count", value) is True
