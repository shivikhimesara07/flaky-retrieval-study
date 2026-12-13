import pytest
import copy
from typing import Any, Dict, Tuple

# --- Mocking Dependencies ---
# In a real project, these would be imported from ljson.base.generic.
# We define them here to make the test file self-contained and runnable.

# Mocking datatypes (assuming it's a tuple of valid types)
class MockDatatype:
    pass
MockDatatypeTuple = (int, str, float, MockDatatype)

# Mocking python_datatype_by_name (mapping type name string to actual type)
def mock_python_datatype_by_name(type_map: Dict[str, type]):
    return type_map

# --- The Class Under Test (copied for context) ---
class Header:
    def __init__(self, descriptor: Dict[str, Any]):
        self.descriptor = descriptor
        # The original constructor logic
        if "__type__" in self.descriptor:
            del self.descriptor["__type__"]

    def check_data(self, key: str, value: Any) -> bool:
        """
        Typecheck the given key value pair
        """
        # Access the mocked global dependencies
        datatypes = MockDatatypeTuple
        python_datatype_by_name = mock_python_datatype_by_name(
            {"integer": int, "string": str, "float": float}
        )
        
        if not key in self.descriptor:
            raise KeyError("Unknown key: {}".format(repr(key)))

        if not isinstance(value, datatypes):
            # Note: This check is slightly odd (isinstance(value, tuple_of_types))
            # but we test the behavior as written. If datatypes was meant to be
            # a single object defining constraints, this check might fail often.
            # We assume the intent here is a quick check against primitive types.
            return False

        if self.descriptor[key]["type"] is None:
            return True

        required_type = self.descriptor[key]["type"]
        
        if isinstance(value, python_datatype_by_name[required_type]):
            return True
        return False

# --- Test Cases ---

@pytest.fixture
def standard_header_descriptor() -> Dict[str, Dict[str, Any]]:
    """Fixture providing a standard descriptor."""
    return {
        "name": {"type": "string", "modifiers": ["required"]},
        "age": {"type": "integer", "modifiers": ["required"]},
        "height": {"type": "float", "modifiers": ["optional"]},
        "misc": {"modifiers": ["optional"]} # No explicit type
    }

def test_key_not_found_raises_keyerror(standard_header_descriptor):
    """Test that checking a non-existent key raises KeyError."""
    header = Header(standard_header_descriptor)
    
    with pytest.raises(KeyError, match="Unknown key: 'nonexistent_key'"):
        header.check_data("nonexistent_key", "value")

def test_no_type_specified_passes_check(standard_header_descriptor):
    """Test that if 'type' is None (or missing), the check passes (returns True)."""
    header = Header(standard_header_descriptor)
    
    # Test the 'misc' field which has no 'type' key
    assert header.check_data("misc", 123) is True

def test_type_matches_integer(standard_header_descriptor):
    """Test successful type checking for 'integer'."""
    header = Header(standard_header_descriptor)
    
    # Test successful match
    assert header.check_data("age", 30) is True

def test_type_matches_string(standard_header_descriptor):
    """Test successful type checking for 'string'."""
    header = Header(standard_header_descriptor)
    
    # Test successful match
    assert header.check_data("name", "Alice") is True

def test_type_matches_float(standard_header_descriptor):
    """Test successful type checking for 'float'."""
    header = Header(standard_header_descriptor)
    
    # Test successful match
    assert header.check_data("height", 1.75) is True

def test_type_mismatch_returns_false(standard_header_descriptor):
    """Test failure when the value type does not match the required type."""
    header = Header(standard_header_descriptor)
    
    # Age is 'integer', but we pass a string
    assert header.check_data("age", "twenty") is False
    
    # Name is 'string', but we pass an integer
    assert header.check_data("name", 123) is False

def test_value_is_not_a_base_datatype(standard_header_descriptor):
    """
    Test case where the value type itself is not recognized by the initial 
    isinstance(value, datatypes) check (e.g., a custom class instance).
    """
    header = Header(standard_header_descriptor)
    
    # Create a mock object that is not int, str, or float
    class CustomObject:
        pass
    
    custom_value = CustomObject()
    
    # Since the check runs 'if not isinstance(value, datatypes): return False', 
    # this should immediately return False regardless of the descriptor type.
    assert header.check_data("age", custom_value) is False

def test_header_initialization_removes_type_attribute(standard_header_descriptor):
    """Ensure the __type__ field is correctly removed during initialization."""
    descriptor_copy = copy.deepcopy(standard_header_descriptor)
    descriptor_copy["name"]["__type__"] = "string"
    
    header = Header(descriptor_copy)
    
    # Check that the internal descriptor state reflects the removal
    assert "__type__" not in header.descriptor["name"]

def test_check_data_behavior_with_optional_fields(standard_header_descriptor):
    """
    Test that the mechanism works correctly even when fields are optional.
    The logic relies purely on the 'type' field, not 'modifiers'.
    """
    header = Header(standard_header_descriptor)
    
    # Check 'height' (optional, float type)
    # 1. Good case
    assert header.check_data("height", 1.8) is True
    # 2. Bad case
    assert header.check_data("height", "short") is False

    # Check 'misc' (optional, no type specified)
    # 1. Good case (any value passes the type check)
    assert header.check_data("misc", None) is True
    assert header.check_data("misc", 0) is True
