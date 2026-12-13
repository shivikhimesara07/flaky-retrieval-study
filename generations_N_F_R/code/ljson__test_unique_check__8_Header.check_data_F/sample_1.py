import pytest
import copy
import typing
from ljson.base.generic import Header

# --- Mocks for dependencies ---
# In a real project, these would be imported from relevant modules.
# We define minimal versions here to ensure the tests run independently.

# 1. Mock datatypes (assuming it's a set of allowed types)
datatypes = {str, int, float}

# 2. Mock python_datatype_by_name (mapping type name string to actual class)
# We define a few types the system might use.
class CustomType:
    pass
class OtherType:
    pass

python_datatype_by_name = {
    "string": str,
    "integer": int,
    "floating": float,
    "custom": CustomType,
    "other": OtherType
}

# --- Helper function to set up a header ---
def setup_header(descriptor_type: str = None, key_type: str = None):
    """
    Sets up a header descriptor with the necessary structure.
    """
    # Base descriptor structure
    descriptor = {
        "some_key": {"type": descriptor_type},
        "other_key": {"type": key_type}
    }
    
    # Initialize Header (which strips __type__)
    header = Header(descriptor)
    return header

# --- Test Cases ---

def test_check_data_key_not_found_raises_keyerror():
    """
    Test case where the key does not exist in the descriptor.
    Should raise KeyError.
    """
    header = setup_header()
    
    with pytest.raises(KeyError, match="Unknown key: 'unknown_key'"):
        header.check_data("unknown_key", None)

def test_check_data_initial_datatypes_check_fails():
    """
    Test case where the value is not an instance of any type allowed by the global 'datatypes' set.
    (e.g., if datatypes is {str, int}, passing a tuple should fail immediately).
    """
    # Setup a header where the key *does* exist, but the value type is outside the
    # assumed scope of 'datatypes' (which is {str, int, float}).
    header = setup_header(key_type="string") 
    
    # A tuple is not in {str, int, float}
    value_outside_scope = (1, 2) 

    # The function should short-circuit and return False before checking the specific type
    assert header.check_data("other_key", value_outside_scope) is False

def test_check_data_no_type_specified_returns_true():
    """
    Test case where the type field in the descriptor is None.
    The check should pass regardless of the value (as long as it passes the initial datatypes check).
    """
    # Setup header where the type for 'some_key' is None
    header = setup_header(descriptor_type=None)
    
    # Check with a value that passes the preliminary datatypes check (e.g., a string)
    assert header.check_data("some_key", "test_value") is True
    
    # Check with a value that fails the preliminary datatypes check (e.g., a tuple)
    # In this specific scenario, the initial check (Rule 2) should still execute first.
    assert header.check_data("some_key", (1, 2)) is False

def test_check_data_type_matches_returns_true():
    """
    Test case where the value matches the expected type defined in the descriptor.
    """
    # Test 1: String type match
    header_str = setup_header(key_type="string")
    assert header_str.check_data("other_key", "valid_string") is True

    # Test 2: Integer type match
    header_int = setup_header(key_type="integer")
    assert header_int.check_data("other_key", 123) is True

    # Test 3: Custom type match
    header_custom = setup_header(key_type="custom")
    custom_instance = CustomType()
    assert header_custom.check_data("other_key", custom_instance) is True

def test_check_data_type_mismatch_returns_false():
    """
    Test case where the value does not match the expected type defined in the descriptor.
    """
    # Setup header expecting an integer
    header_int = setup_header(key_type="integer")

    # Pass a string instead of an integer
    assert header_int.check_data("other_key", "this is a string") is False
    
    # Setup header expecting a string
    header_str = setup_header(key_type="string")
    
    # Pass an integer instead of a string
    assert header_str.check_data("other_key", 12345) is False
