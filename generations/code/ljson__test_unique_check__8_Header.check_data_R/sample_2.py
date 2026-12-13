import pytest
from ljson.base.generic import Header

# --- MOCKING EXTERNAL DEPENDENCIES ---
# Since datatypes and python_datatype_by_name are not provided,
# we must mock them to allow the Header class methods to function.

# 1. Mock datatypes
class MockDatatype:
    pass
datatypes = MockDatatype()

# 2. Mock types (e.g., if 'int' maps to 'int')
class MockInt: pass
class MockStr: pass

# 3. Mock python_datatype_by_name
python_datatype_by_name = {
    "int": MockInt,
    "str": MockStr
}
# ------------------------------------

@pytest.fixture
def basic_header():
    """Fixture for a header with defined types."""
    descriptor = {
        "name": {"type": "str"},
        "age": {"type": "int"}
    }
    return Header(descriptor)

@pytest.fixture
def header_no_type():
    """Fixture for a header where a type is None."""
    descriptor = {
        "name": {"type": None},
        "age": {"type": None}
    }
    return Header(descriptor)

@pytest.fixture
def header_no_fields():
    """Fixture for an empty header descriptor."""
    descriptor = {}
    return Header(descriptor)

def test_check_data_unknown_key_raises_keyerror(basic_header):
    """Test that a KeyError is raised if the key is not in the descriptor."""
    with pytest.raises(KeyError) as excinfo:
        basic_header.check_data("unknown_field", 1)
    assert "Unknown key: 'unknown_field'" in str(excinfo.value)

def test_check_data_value_not_datatype(basic_header):
    """Test that check_data returns False if the value is not an instance of datatypes."""
    # We use a standard object that is not MockDatatype
    bad_value = object()
    
    # Check a field ('name') which has a defined type ('str')
    # The check happens before the type matching, but for this test, we are testing the 'isinstance(value, datatypes)' check.
    # Since our mock datatypes is a class, any non-instance object will fail this check.
    
    # Note: In a real implementation, datatypes might be a metaclass or collection, 
    # but based on the provided code structure, we test the branch:
    # if(not isinstance(value, datatypes)): return False
    
    # We need a key that has a defined type (e.g., 'name')
    # If the value is not an instance of the abstract 'datatypes' container, it should fail early.
    result = basic_header.check_data("name", bad_value)
    assert result is False

def test_check_data_type_none_returns_true(header_no_type):
    """Test that check_data returns True if the descriptor type is None."""
    # The type check (self.descriptor[key]["type"] == None) should pass
    assert header_no_type.check_data("name", "anything") is True
    assert header_no_type.check_data("age", 123) is True

def test_check_data_type_match_returns_true(basic_header):
    """Test that check_data returns True when the value matches the specified type."""
    # Test 'str' type
    assert basic_header.check_data("name", "Alice") is True
    
    # Test 'int' type
    assert basic_header.check_data("age", 12) is True

def test_check_data_type_mismatch_returns_false(basic_header):
    """Test that check_data returns False when the value does not match the specified type."""
    # Test 'str' type with integer
    assert basic_header.check_data("name", 123) is False
    
    # Test 'int' type with string
    assert basic_header.check_data("age", "twelve") is False

# Optional: Test initialization context (not strictly required for check_data, but good practice)
def test_header_initialization_removes_type(basic_header):
    """Ensure that the internal __type__ key is removed during initialization."""
    # Create a fresh descriptor to check the state
    descriptor = {
        "name": {"__type__": "str", "type": "str"},
    }
    header = Header(descriptor)
    
    # Check that the internal structure is clean
    assert "__type__" not in header.descriptor["name"]
    assert "type" in header.descriptor["name"]
