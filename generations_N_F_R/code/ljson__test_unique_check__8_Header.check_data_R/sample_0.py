import pytest
from ljson.base.generic import Header
import typing
import types

# --- MOCKING ENVIRONMENT ---
# Since the full project environment (datatypes, python_datatype_by_name) 
# is not provided, we define mocks that satisfy the logic flow of check_data.

# 1. Define mock datatypes
class MockDatatype:
    pass

# 2. Define mock types that correspond to names
class MockStringType(str):
    pass

class MockIntegerType(int):
    pass

# 3. Mock the required global constants
datatypes = MockDatatype() # Used in the check: `if(not isinstance(value, datatypes)):`
python_datatype_by_name = {
    "string": MockStringType,
    "integer": MockIntegerType
}

# --- TEST FIXTURE SETUP ---

@pytest.fixture
def setup_header():
    """
    Provides a basic header descriptor for testing.
    """
    # Case 1: Specific type defined
    descriptor = {
        "name": {"type": "string"},
        "age": {"type": "integer"},
        # Case 2: No type defined (None)
        "is_active": {"type": None} 
    }
    header = Header(descriptor)
    return header

# --- TEST CASES ---

def test_check_data_unknown_key_raises_keyerror(setup_header):
    """
    Test case 1: Key is not present in the descriptor. Should raise KeyError.
    """
    header = setup_header
    
    with pytest.raises(KeyError) as excinfo:
        # Using a key not defined in the descriptor
        header.check_data("zipcode", 12345)
    
    assert "Unknown key: 'zipcode'" in str(excinfo.value)

def test_check_data_value_not_an_instance_of_datatypes(setup_header):
    """
    Test case 2: Value is not an instance of the generic 'datatypes' marker object.
    Should return False (this covers scenarios where the value is None, an object 
    without specific type declaration, etc.).
    """
    header = setup_header
    
    # The check is `if(not isinstance(value, datatypes)):`
    
    # Test 2a: A standard Python object that isn't a MockDatatype
    assert header.check_data("name", 123) is False 
    
    # Test 2b: None
    assert header.check_data("age", None) is False


def test_check_data_type_is_none_always_true(setup_header):
    """
    Test case 3: The type in the descriptor is None (flexible). Should return True.
    """
    header = setup_header
    
    # Check a key where the type is defined as None
    # The value can be anything, and it should pass the check.
    assert header.check_data("is_active", 1) is True
    assert header.check_data("is_active", "some string") is True


def test_check_data_exact_type_match_is_true(setup_header):
    """
    Test case 4: The provided value matches the specific type defined in the descriptor.
    """
    header = setup_header

    # Test 4a: String match
    name_value = MockStringType("Alice")
    assert header.check_data("name", name_value) is True

    # Test 4b: Integer match
    age_value = MockIntegerType(30)
    assert header.check_data("age", age_value) is True


def test_check_data_type_mismatch_is_false(setup_header):
    """
    Test case 5: The provided value does not match the specific type defined in the descriptor.
    """
    header = setup_header

    # Test 5a: Trying to pass an integer to a 'string' field
    age_value = 123 
    # This value is an int, but the descriptor expects 'string'
    assert header.check_data("name", age_value) is False

    # Test 5b: Trying to pass a string to an 'integer' field
    name_value = "Bob"
    # This value is a str, but the descriptor expects 'integer'
    assert header.check_data("age", name_value) is False
