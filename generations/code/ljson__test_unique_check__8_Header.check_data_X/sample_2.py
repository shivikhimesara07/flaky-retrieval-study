import pytest
import copy
from ljson.base.generic import Header

# --- Mocking Dependencies ---
# Since the actual project structure and dependencies are not available,
# we mock the necessary components (datatypes and python_datatype_by_name)
# to allow the function under test (Header.check_data) to run.

class MockDatatypes:
    """Mock class representing the base type check."""
    def __init__(self, *args, **kwargs):
        pass

# Define various concrete types for testing
class MockInt(MockDatatypes): pass
class MockStr(MockDatatypes): pass
class MockList(MockDatatypes): pass
class MockFloat(MockDatatypes): pass

# Simulate the global mappings used by the function
datatypes = MockDatatypes

python_datatype_by_name = {
    "int": MockInt,
    "str": MockStr,
    "list": MockList,
    "float": MockFloat,
}

# --- Helper Class/Setup ---

def create_header(descriptor):
    """Helper function to initialize Header with a descriptor."""
    # We ensure the descriptor doesn't contain '__type__' for clean setup
    temp_desc = copy.deepcopy(descriptor)
    if "__type__" in temp_desc:
        del temp_desc["__type__"]
    return Header(temp_desc)

# --- Test Cases ---

def test_check_data_unknown_key():
    """Tests that a KeyError is raised if the key is not in the descriptor."""
    descriptor = {"a": {"type": "int"}}
    header = create_header(descriptor)
    
    with pytest.raises(KeyError) as e:
        header.check_data("b", 10)
    
    assert "Unknown key: 'b'" in str(e.value)

def test_check_data_invalid_datatype_initial_filter():
    """Tests that if the value fails the initial datatypes check, it returns False."""
    descriptor = {"a": {"type": "int"}}
    header = create_header(descriptor)
    
    # An object that does not inherit from datatypes (MockDatatypes)
    class InvalidType: pass
    invalid_value = InvalidType()
    
    # Note: The initial check is `if(not isinstance(value, datatypes)): return False`
    assert header.check_data("a", invalid_value) is False

# --- Success Cases ---

def test_check_data_success_no_type_specified():
    """Tests that if 'type' is None, the check passes regardless of the value."""
    descriptor = {"a": {"type": None}}
    header = create_header(descriptor)
    
    # Use a value that would normally fail type checks
    class InvalidType: pass
    assert header.check_data("a", InvalidType()) is True

def test_check_data_success_explicit_type_match():
    """Tests success when the value matches the explicit type specified."""
    descriptor = {"age": {"type": "int"}}
    header = create_header(descriptor)
    
    value = 123
    assert header.check_data("age", value) is True

def test_check_data_success_other_types_match():
    """Tests success with different types (string, list, float)."""
    header_str = create_header({"name": {"type": "str"}})
    assert header_str.check_data("name", "test") is True
    
    header_list = create_header({"items": {"type": "list"}})
    assert header_list.check_data("items", [1, 2]) is True

    header_float = create_header({"price": {"type": "float"}})
    assert header_float.check_data("price", 99.9) is True


# --- Failure Cases (Type Mismatch) ---

def test_check_data_failure_type_mismatch():
    """Tests failure when the value is of a different type than specified."""
    descriptor = {"count": {"type": "int"}}
    header = create_header(descriptor)
    
    # Passing a string instead of an int
    assert header.check_data("count", "not an int") is False

def test_check_data_failure_type_mismatch_list_vs_int():
    """Tests failure when the value type is fundamentally different."""
    descriptor = {"data": {"type": "int"}}
    header = create_header(descriptor)
    
    # Passing a list instead of an int
    assert header.check_data("data", [1, 2]) is False
