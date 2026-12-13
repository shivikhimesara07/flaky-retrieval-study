import pytest
import types
import sys
from ljson.base.generic import Header

# --- Mocking dependencies required by the production code ---
# In a real project, these would be imported from other modules.
# We define minimal structures here to make the tests executable.

# Define mock datatypes (e.g., a base type checker)
class MockDatatypes:
    # We assume that 'datatypes' is used to quickly check if a value is
    # even potentially a type recognized by the system (e.g., not a complex object).
    # For simplicity in testing, we'll make this check permissive enough
    # for basic types (str, int, float, bool, list, dict).
    pass

datatypes = MockDatatypes()

# Define a dictionary mapping type names to actual Python types
# This simulates what `python_datatype_by_name` would contain.
python_datatype_by_name = {
    "string": str,
    "integer": int,
    "float": float,
    "boolean": bool,
    "list": list,
    "dictionary": dict
}

# -------------------------------------------------------------

def setup_header(descriptor, key_name="test_key"):
    """Helper function to create a Header instance."""
    return Header(descriptor)

def test_check_data_key_not_found():
    """Test that KeyError is raised if the key does not exist in the descriptor."""
    # Descriptor containing only one key
    descriptor = {"existing_key": {"type": "string"}}
    header = setup_header(descriptor)

    # Test with an unknown key
    with pytest.raises(KeyError) as excinfo:
        header.check_data("unknown_key", "value")

    assert "Unknown key: 'unknown_key'" in str(excinfo.value)


def test_check_data_value_not_recognized_datatype():
    """Test that False is returned if the value is not a recognized base datatype."""
    # We use an object instance that is not a standard primitive type (str, int, list, etc.)
    class CustomObject:
        pass

    descriptor = {"test_key": {"type": "string"}}
    header = setup_header(descriptor)

    # Check with the custom object
    assert header.check_data("test_key", CustomObject()) is False


def test_check_data_no_type_constraint():
    """Test that True is returned if the 'type' field is None."""
    descriptor = {"test_key": {"type": None}}
    header = setup_header(descriptor)

    # The value type doesn't matter, as long as the key exists
    assert header.check_data("test_key", 123) is True
    assert header.check_data("test_key", "some string") is True
    assert header.check_data("test_key", None) is True


# --- Specific Type Matching Tests ---

def test_check_data_specific_type_match_int():
    """Test successful type checking for integers."""
    descriptor = {"age": {"type": "integer"}}
    header = setup_header(descriptor)
    
    # Positive case
    assert header.check_data("age", 42) is True

def test_check_data_specific_type_match_string():
    """Test successful type checking for strings."""
    descriptor = {"name": {"type": "string"}}
    header = setup_header(descriptor)
    
    # Positive case
    assert header.check_data("name", "Alice") is True

def test_check_data_specific_type_match_float():
    """Test successful type checking for floats."""
    descriptor = {"score": {"type": "float"}}
    header = setup_header(descriptor)
    
    # Positive case
    assert header.check_data("score", 3.14) is True

def test_check_data_specific_type_match_list():
    """Test successful type checking for lists."""
    descriptor = {"items": {"type": "list"}}
    header = setup_header(descriptor)
    
    # Positive case
    assert header.check_data("items", [1, 2, 3]) is True


# --- Specific Type Mismatch Tests ---

def test_check_data_specific_type_mismatch_int_vs_string():
    """Test failure when the value is a string but the type is integer."""
    descriptor = {"age": {"type": "integer"}}
    header = setup_header(descriptor)
    
    # Negative case
    assert header.check_data("age", "forty-two") is False

def test_check_data_specific_type_mismatch_string_vs_integer():
    """Test failure when the value is an integer but the type is string."""
    descriptor = {"name": {"type": "string"}}
    header = setup_header(descriptor)

    # Negative case
    assert header.check_data("name", 123) is False

def test_check_data_specific_type_mismatch_float_vs_int():
    """Test failure when the value is an integer but the type is float."""
    # Note: Python's isinstance allows int to be an instance of supertypes,
    # but here we are checking against the exact class defined in the descriptor.
    # Since int is not a subclass of float, this should fail.
    descriptor = {"score": {"type": "float"}}
    header = setup_header(descriptor)
    
    # Test if int (123) is instance of float -> False
    assert header.check_data("score", 123) is False
