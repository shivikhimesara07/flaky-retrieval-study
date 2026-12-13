import pytest
from unittest import mock
from ljson.base.generic import Header

# --- Mocking Dependencies ---
# In a real project, these would be imported from ljson.
# We define minimal versions here to make the tests runnable.

# Mock datatypes (assuming it's a set or tuple of accepted types)
MOCK_DATATYPES = (int, str, list, dict, tuple)

# Mock python_datatype_by_name (assuming it maps a string type name to a class)
MOCK_PYTHON_DATATYPE_BY_NAME = {
    "string": str,
    "integer": int,
    "array": list,
    "object": dict,
    "tuple": tuple
}

# Patch the modules where these dependencies are used
@pytest.fixture(autouse=True)
def patch_dependencies():
    with mock.patch('ljson.base.generic.datatypes', MOCK_DATATYPES), \
         mock.patch('ljson.base.generic.python_datatype_by_name', MOCK_PYTHON_DATATYPE_BY_NAME):
        yield

# --- Test Class ---

def setup_header(descriptor):
    """Helper to instantiate Header for tests."""
    # We need to manually bypass the initialization cleanup if we were testing the constructor,
    # but here we just ensure the object structure is correct.
    return Header(descriptor)

def test_check_data_raises_keyerror_if_key_is_unknown():
    """Test case: If the key does not exist in the descriptor, KeyError must be raised."""
    descriptor = {"field1": {"type": "string"}}
    header = setup_header(descriptor)

    with pytest.raises(KeyError) as excinfo:
        header.check_data("unknown_field", "value")

    assert "Unknown key: repr('unknown_field')" in str(excinfo.value)

def test_check_data_returns_false_if_value_is_not_a_datatype():
    """Test case: If the value is not one of the accepted datatypes, return False."""
    descriptor = {"field1": {"type": "string"}}
    header = setup_header(descriptor)

    # Test with a non-standard type (e.g., a complex object not in MOCK_DATATYPES)
    class NonDatatype: pass
    non_datatype_instance = NonDatatype()

    assert header.check_data("field1", non_datatype_instance) is False

def test_check_data_returns_true_if_type_is_none_regardless_of_value():
    """Test case: If the 'type' constraint is None, the check should pass."""
    descriptor = {"field1": {"type": None}}
    header = setup_header(descriptor)

    # Test with a value that might otherwise be rejected (e.g., a float if we only accepted int)
    assert header.check_data("field1", 3.14) is True

def test_check_data_returns_true_when_type_matches_string():
    """Test case: Check passes when the value matches the 'string' type."""
    descriptor = {"field1": {"type": "string"}}
    header = setup_header(descriptor)

    assert header.check_data("field1", "hello") is True

def test_check_data_returns_true_when_type_matches_integer():
    """Test case: Check passes when the value matches the 'integer' type."""
    descriptor = {"field1": {"type": "integer"}}
    header = setup_header(descriptor)

    assert header.check_data("field1", 123) is True

def test_check_data_returns_true_when_type_matches_list():
    """Test case: Check passes when the value matches the 'array' (list) type."""
    descriptor = {"field1": {"type": "array"}}
    header = setup_header(descriptor)

    assert header.check_data("field1", [1, 2]) is True

def test_check_data_returns_true_when_type_matches_dict():
    """Test case: Check passes when the value matches the 'object' (dict) type."""
    descriptor = {"field1": {"type": "object"}}
    header = setup_header(descriptor)

    assert header.check_data("field1", {"a": 1}) is True

def test_check_data_returns_true_when_type_matches_tuple():
    """Test case: Check passes when the value matches the 'tuple' type."""
    descriptor = {"field1": {"type": "tuple"}}
    header = setup_header(descriptor)

    assert header.check_data("field1", (1, 2)) is True

def test_check_data_returns_false_when_type_does_not_match():
    """Test case: Check fails when the value type does not match the specified type."""
    # We specify 'integer' (int), but provide a string
    descriptor = {"field1": {"type": "integer"}}
    header = setup_header(descriptor)

    assert header.check_data("field1", "not an int") is False

def test_check_data_returns_false_when_type_is_too_specific():
    """Test case: Check fails when a value of a compatible type is provided, but the specification is stricter (e.g., expecting a specific subclass)."""
    # Although Python typing is dynamic, this test ensures that if the specified type (e.g., 'integer') 
    # is used, and the value is not an instance of that type, it fails. 
    # For simplicity, we test if an integer is provided when a string is expected.
    
    # Specifying 'string', providing an int
    descriptor = {"field1": {"type": "string"}}
    header = setup_header(descriptor)
    
    assert header.check_data("field1", 123) is False
