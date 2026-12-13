import pytest
from ljson.base.generic import Header

# --- Mocking necessary external dependencies for testing ---

# Mock datatypes
class MockDatatypes:
    pass
datatypes = MockDatatypes()

# Mock python_datatype_by_name mapping
# We need to map type names (strings) to actual Python types (classes)
python_datatype_by_name = {
    "int": int,
    "str": str,
    "float": float,
    "bool": bool,
}

# --- Test Setup ---

@pytest.fixture
def setup_header_and_descriptor():
    """Fixture providing a base Header instance."""
    # Descriptor structure: {key: {"type": type_str, ...}}
    descriptor = {
        "id": {"type": "int"},
        "name": {"type": "str"},
        "is_active": {"type": "bool"},
        "notes": {"type": None},  # Type explicitly None
        "age": {"type": "float"},
    }
    header = Header(descriptor)
    return header

# --- Test Cases ---

def test_check_data_unknown_key(setup_header_and_descriptor):
    """
    Tests that check_data raises KeyError if the key is not in the descriptor.
    """
    header = setup_header_and_descriptor
    with pytest.raises(KeyError) as excinfo:
        header.check_data("non_existent_key", 123)
    assert "Unknown key: 'non_existent_key'" in str(excinfo.value)

def test_check_data_invalid_value_type(setup_header_and_descriptor):
    """
    Tests that check_data returns False if the value does not conform to datatypes.
    """
    header = setup_header_and_descriptor
    # We use a value that is not an instance of MockDatatypes
    class NonDatatype:
        pass
    
    # Test against the 'id' field (which expects an int)
    result = header.check_data("id", NonDatatype())
    assert result is False

def test_check_data_no_type_specified(setup_header_and_descriptor):
    """
    Tests that check_data returns True if the descriptor type is None (no check needed).
    """
    header = setup_header_and_descriptor
    # Field 'notes' has type: None
    result = header.check_data("notes", "Some arbitrary string")
    assert result is True

def test_check_data_valid_type_match(setup_header_and_descriptor):
    """
    Tests successful type validation when the value matches the specified type.
    """
    header = setup_header_and_descriptor

    # Test 'id' (int)
    assert header.check_data("id", 123) is True
    
    # Test 'name' (str)
    assert header.check_data("name", "Alice") is True
    
    # Test 'is_active' (bool)
    assert header.check_data("is_active", True) is True

def test_check_data_invalid_type_mismatch(setup_header_and_descriptor):
    """
    Tests type validation failure when the value does not match the specified type.
    """
    header = setup_header_and_descriptor

    # Test 'id' (int) with a string
    assert header.check_data("id", "123") is False
    
    # Test 'name' (str) with an integer
    assert header.check_data("name", 123) is False
    
    # Test 'age' (float) with a string
    assert header.check_data("age", "twenty") is False
