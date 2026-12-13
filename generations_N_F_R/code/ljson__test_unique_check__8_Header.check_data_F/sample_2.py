import pytest
import copy
from ljson.base.generic import Header

# --- Mocking Dependencies ---
# In a real project, these would be imported from internal modules.
# We define minimal versions needed for Header.check_data to run.

class MockDatatypes:
    """A placeholder for the actual set of fundamental data types."""
    def __init__(self):
        self.types = {str, int, float, bool, tuple, list, dict}

# Initialize the mock datatypes object
datatypes = MockDatatypes()

# Map type names (from the descriptor) to actual Python types
# This mimics python_datatype_by_name[type_name]
python_datatype_by_name = {
    "string": str,
    "integer": int,
    "float": float,
    "boolean": bool,
    "list": list
}

# --- Fixtures and Setup ---

@pytest.fixture
def default_descriptor():
    """Provides a standard descriptor for testing."""
    return {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "age": {"type": "integer"},
        "description": {"type": None},
    }

@pytest.fixture
def header_instance(default_descriptor):
    """Creates a Header object ready for testing."""
    return Header(default_descriptor)

# --- Test Cases ---

def test_check_data_key_not_found(header_instance):
    """
    Test Case 1: check_data raises KeyError if the key does not exist
    in the descriptor.
    """
    with pytest.raises(KeyError, match="Unknown key"):
        header_instance.check_data("nonexistent_key", 123)

def test_check_data_type_none_returns_true(header_instance):
    """
    Test Case 2: check_data returns True if the field has no specified type.
    (Uses 'description' field in the default descriptor).
    """
    # Value doesn't matter if type is None
    assert header_instance.check_data("description", None) is True

def test_check_data_value_not_basic_type(header_instance):
    """
    Test Case 3: check_data returns False if the value is not a recognized
    basic datatype (even if it's an object).
    """
    # Create a type that is not in our mock datatypes set
    class CustomObject: pass
    
    # Test with the 'name' key (expects str) but provides the CustomObject
    assert header_instance.check_data("name", CustomObject()) is False

def test_check_data_type_matches(header_instance):
    """
    Test Case 4: check_data returns True when the value matches the expected type.
    """
    # Test 'name' (string)
    assert header_instance.check_data("name", "Alice") is True

    # Test 'age' (integer)
    assert header_instance.check_data("age", 123) is True
    
    # Test 'description' (None type, already tested, but good to cover)
    assert header_instance.check_data("description", [1, 2]) is True # Type is None

def test_check_data_type_mismatch(header_instance):
    """
    Test Case 5: check_data returns False when the value does not match the expected type.
    """
    # Test 'name' (expects string) but provides an integer
    assert header_instance.check_data("name", 123) is False
    
    # Test 'age' (expects integer) but provides a float
    assert header_instance.check_data("age", 123.4) is False
    
    # Test 'age' (expects integer) but provides a string
    assert header_instance.check_data("age", "twenty") is False
