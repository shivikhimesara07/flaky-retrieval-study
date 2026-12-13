import pytest
import copy
from typing import Any, Dict

# --- MOCKING DEPENDENCIES ---
# In a real project, these would be imported from ljson.base.generic or ljson.base.datatypes
class MockBaseType:
    """A stand-in for the base class that datatypes might reference."""
    pass

# Simulate the 'datatypes' set/base class check (Check 2)
datatypes = (str, int, float, bool, None)

# Simulate the mapping from string name to actual Python type (Check 4)
python_datatype_by_name: Dict[str, Any] = {
    "string": str,
    "integer": int,
    "float": float,
    "boolean": bool,
    "null": type(None),
}

# --- IMPORTING SUT ---
# We must define a minimal structure for Header to work
class Header:
    def __init__(self, descriptor):
        self.descriptor = copy.copy(descriptor)
        if "__type__" in self.descriptor:
            del self.descriptor["__type__"]

    def check_data(self, key, value):
        """
        Typecheck the given key value pair
        """
        if (not key in self.descriptor):
            raise KeyError("Unknown key: {}".format(repr(key)))

        # Check 2: Initial broad type check
        if (not isinstance(value, datatypes)):
            return False

        # Check 3: No specific type defined
        if (self.descriptor[key]["type"] is None):
            return True

        # Check 4: Specific type check
        required_type = python_datatype_by_name.get(self.descriptor[key]["type"])
        if required_type is None:
             # Handle case where type string is unknown
             return False 
             
        if (isinstance(value, required_type)):
            return True
        
        return False

# --- TEST DESCRIPTORS ---
# A basic descriptor structure
DEFAULT_DESCRIPTOR = {
    "id": {"type": "integer"},
    "name": {"type": "string"},
    "is_active": {"type": "boolean"},
    "value": {"type": None}, # No specific type check
    "optional_data": {"type": "float"},
}


def test_check_data_key_not_found():
    """
    Tests that a KeyError is raised if the key does not exist in the descriptor.
    """
    header = Header(DEFAULT_DESCRIPTOR)

    with pytest.raises(KeyError) as excinfo:
        header.check_data("non_existent_key", 123)
    
    assert "Unknown key: 'non_existent_key'" in str(excinfo.value)


def test_check_data_no_type_specified_passes():
    """
    Tests the case where the descriptor type is None, which should always pass 
    (provided the value itself is a known fundamental type, which it is here).
    """
    header = Header(DEFAULT_DESCRIPTOR)
    
    # Key 'value' has {"type": None}
    assert header.check_data("value", "any_value") is True


def test_check_data_type_matches_passes():
    """
    Tests that check_data returns True when the value matches the specified type.
    """
    header = Header(DEFAULT_DESCRIPTOR)
    
    # Test integer match
    assert header.check_data("id", 42) is True
    
    # Test string match
    assert header.check_data("name", "test_name") is True
    
    # Test boolean match
    assert header.check_data("is_active", True) is True
    
    # Test float match
    assert header.check_data("optional_data", 3.14) is True


def test_check_data_type_mismatch_fails():
    """
    Tests that check_data returns False when the value does not match the specified type.
    """
    header = Header(DEFAULT_DESCRIPTOR)
    
    # id is 'integer', but value is string
    assert header.check_data("id", "42") is False
    
    # name is 'string', but value is integer
    assert header.check_data("name", 123) is False

    # is_active is 'boolean', but value is integer
    assert header.check_data("is_active", 1) is False


def test_check_data_initial_type_check_fails():
    """
    Tests the initial `isinstance(value, datatypes)` check (Check 2).
    If the value is not one of the fundamental types (str, int, float, bool, None), 
    it should fail early, even if the descriptor type matches.
    """
    header = Header(DEFAULT_DESCRIPTOR)
    
    # Test with an arbitrary class instance
    class CustomObject:
        pass
    
    custom_obj = CustomObject()
    
    # The check should fail because CustomObject is not in datatypes
    assert header.check_data("name", custom_obj) is False
    
    # Test with a list
    assert header.check_data("name", [1, 2]) is False


def test_check_data_edge_case_null_type():
    """
    Tests the handling of the 'null' type string, which should map to NoneType.
    """
    null_descriptor = {
        "field": {"type": "null"}
    }
    header = Header(null_descriptor)
    
    # Null value should pass the specific type check
    assert header.check_data("field", None) is True
    
    # A non-null value should fail the specific type check
    assert header.check_data("field", "some_string") is False
