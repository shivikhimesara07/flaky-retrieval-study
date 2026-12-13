import pytest
from ljson.base.generic import Header

# --- Mocking Dependencies required by the method ---
# In a real environment, these would be imported from ljson.
# We define simple mocks here to make the unit test executable.

# Mock datatypes (assuming this is a set of allowed types)
class MockInt: pass
class MockStr: pass
class MockFloat: pass

datatypes = {MockInt, MockStr, MockFloat}

# Mock the mapping from string type name to actual Python class
python_datatype_by_name = {
    "int": MockInt,
    "str": MockStr,
    "float": MockFloat,
}

# Helper function to create a Header instance with a specific descriptor
def setup_header(descriptor):
    # Simulate the constructor logic
    header = Header(descriptor)
    if "__type__" in header.descriptor:
        del header.descriptor["__type__"]
    return header

# --- Test Cases ---

def test_check_data_unknown_key():
    """Tests that a KeyError is raised if the key is not in the descriptor."""
    descriptor = {"age": {"type": "int"}}
    header = setup_header(descriptor)

    with pytest.raises(KeyError) as excinfo:
        header.check_data("name", "Bob")

    assert "Unknown key: 'name'" in str(excinfo.value)

def test_check_data_value_not_allowed_datatype():
    """Tests that False is returned if the value is not among the allowed datatypes."""
    descriptor = {"name": {"type": "str"}}
    header = setup_header(descriptor)

    # Use a type not in our mock 'datatypes'
    class UnallowedType: pass
    value = UnallowedType()

    result = header.check_data("name", value)
    assert result is False

def test_check_data_no_type_specified_allows_any_type():
    """Tests that if 'type' is None, the data check passes regardless of value type."""
    descriptor = {"data": {"type": None}}
    header = setup_header(descriptor)

    # Test with different value types
    assert header.check_data("data", 123) is True
    assert header.check_data("data", "hello") is True
    assert header.check_data("data", 3.14) is True

def test_check_data_type_matches_success():
    """Tests successful type checking when the value matches the required type."""
    descriptor = {"age": {"type": "int"}}
    header = setup_header(descriptor)

    # Test successful match
    assert header.check_data("age", MockInt()) is True

def test_check_data_type_mismatch_failure():
    """Tests failure when the value does not match the required type."""
    descriptor = {"age": {"type": "int"}}
    header = setup_header(descriptor)

    # Test mismatch (passing a string when int is required)
    assert header.check_data("age", MockStr()) is False

def test_check_data_different_types_success():
    """Tests success for various specified types."""
    descriptor = {
        "s_data": {"type": "str"},
        "i_data": {"type": "int"},
        "f_data": {"type": "float"},
    }
    header = setup_header(descriptor)

    assert header.check_data("s_data", MockStr()) is True
    assert header.check_data("i_data", MockInt()) is True
    assert header.check_data("f_data", MockFloat()) is True

def test_check_data_key_with_none_type_and_mismatch_value():
    """
    Although the descriptor says None, the value is technically incorrect.
    However, the logic dictates that if type is None, it returns True immediately.
    This test verifies the short-circuit behavior.
    """
    descriptor = {"data": {"type": None}}
    header = setup_header(descriptor)
    
    class BadType: pass
    
    # The function should return True because it hits the `if(self.descriptor[key]["type"] == None): return True` line first.
    assert header.check_data("data", BadType()) is True
