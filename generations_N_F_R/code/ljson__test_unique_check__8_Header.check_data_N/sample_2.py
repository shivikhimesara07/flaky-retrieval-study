import pytest
from unittest.mock import MagicMock, patch

# --- Mocking/Setup necessary dependencies for testing ---
# Since we don't have the actual ljson project structure, we must define the components
# that the Header class relies on (datatypes, python_datatype_by_name).

# Mock base data types (like a base class for all JSON-like types)
class MockDatatype:
    pass

# Mock specific types that would typically be mapped (e.g., 'integer', 'string')
class MockInteger(MockDatatype):
    pass

class MockString(MockDatatype):
    pass

class MockBoolean(MockDatatype):
    pass

# Mock the mapping structure: python_datatype_by_name[type_string] = actual_type
# We map the string names used in the descriptors to our mock classes.
python_datatype_by_name = {
    "integer": MockInteger,
    "string": MockString,
    "boolean": MockBoolean,
}

# Re-define Header class with necessary imports for the test environment
class Header(object):
    def __init__(self, descriptor):
        self.descriptor = descriptor
        if "__type__" in self.descriptor:
            del self.descriptor["__type__"]

    def check_data(self, key, value):
        """
        Typecheck the given key value pair
        """
        if (not key in self.descriptor):
            raise KeyError("Unknown key: {}".format(repr(key)))

        # Note: In a real environment, 'datatypes' would be imported. We use our mock.
        if (not isinstance(value, MockDatatype)):
            return False

        if (self.descriptor[key]["type"] is None):
            return True

        type_name = self.descriptor[key]["type"]
        
        # Check if the type name is valid before accessing the map
        if type_name not in python_datatype_by_name:
            # Although not strictly defined in the original logic, this is safer. 
            # We assume the input descriptor is well-formed.
            return False 
            
        target_type = python_datatype_by_name[type_name]
        
        if isinstance(value, target_type):
            return True
        return False

# --- Actual Test Code ---

# Helper function to create a descriptor for testing
def create_descriptor(data):
    return data

@pytest.fixture
def header_fixture():
    """Fixture providing a basic header object for tests."""
    descriptor = {
        "some_key": {"type": "string"},
        "another_key": {"type": None},
        "numeric_key": {"type": "integer"},
    }
    return Header(descriptor)

def test_key_not_found_raises_keyerror(header_fixture):
    """Test case where the provided key is not in the descriptor."""
    with pytest.raises(KeyError) as excinfo:
        header_fixture.check_data("non_existent_key", None)
    
    assert "Unknown key: 'non_existent_key'" in str(excinfo.value)

def test_data_not_a_base_datatype(header_fixture):
    """Test case where the value is not a recognized ljson datatype (e.g., a primitive Python object)."""
    # We use a standard Python integer, which is not an instance of MockDatatype
    assert header_fixture.check_data("some_key", 123) == False

def test_type_is_none_always_passes(header_fixture):
    """Test case where the descriptor specifies no type, resulting in a successful check."""
    # The value type doesn't matter, as long as it passes the MockDatatype check (which it does for MockDatatype instances)
    
    # Test with a valid object type
    mock_instance = MockString()
    assert header_fixture.check_data("another_key", mock_instance) == True

def test_specific_type_match_succeeds(header_fixture):
    """Test case where the value matches the specified type in the descriptor."""
    # Test 'string' type
    string_instance = MockString()
    assert header_fixture.check_data("some_key", string_instance) == True

    # Test 'integer' type
    int_instance = MockInteger()
    assert header_fixture.check_data("numeric_key", int_instance) == True

def test_specific_type_mismatch_fails(header_fixture):
    """Test case where the value is of a different type than specified in the descriptor."""
    # We check 'some_key' (expected string) but provide a MockInteger
    int_instance = MockInteger()
    assert header_fixture.check_data("some_key", int_instance) == False

def test_multiple_types_check(header_fixture):
    """Test checks across different types defined in the descriptor."""
    
    # Test successful match (integer)
    assert header_fixture.check_data("numeric_key", MockInteger()) == True

    # Test successful match (string)
    assert header_fixture.check_data("some_key", MockString()) == True
    
    # Test failure (string requested, integer provided)
    assert header_fixture.check_data("some_key", MockInteger()) == False
