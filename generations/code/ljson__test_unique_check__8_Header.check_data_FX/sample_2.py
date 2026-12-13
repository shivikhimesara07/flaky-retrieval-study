import pytest
from ljson.base.generic import Header

# --- Mocking Dependencies ---
# We need to mock datatypes and python_datatype_by_name as they are external dependencies 
# used by the method under test.

# Mocking the global set of allowed types
class DatatypesMock:
    def __init__(self):
        # Assuming the project defines datatypes as a set of allowed Python types
        self.allowed = {str, int, float, list, dict, bool, type(None)}

datatypes = DatatypesMock()

# Mocking the type mapping
class TypesMock:
    def __init__(self):
        self.map = {
            "string": str,
            "integer": int,
            "float": float,
            "list": list,
            "dict": dict,
            "boolean": bool,
            "null": type(None)
        }
python_datatype_by_name = TypesMock().map

# --- Test Setup ---

@pytest.fixture
def header_descriptor_valid():
    """A descriptor with a defined type."""
    return {
        "id": {"type": "integer", "modifiers": ["primary"]},
        "name": {"type": "string", "modifiers": []}
    }

@pytest.fixture
def header_descriptor_none():
    """A descriptor where a type is explicitly None."""
    return {
        "data": {"type": None, "modifiers": []}
    }

@pytest.fixture
def header_instance(header_descriptor_valid):
    """A standard Header instance."""
    return Header(header_descriptor_valid)

# --- Test Cases ---

def test_check_data_key_unknown_raises_keyerror(header_instance):
    """Test that providing an unknown key raises KeyError."""
    with pytest.raises(KeyError) as excinfo:
        header_instance.check_data("unknown_key", "value")
    
    assert "Unknown key: 'unknown_key'" in str(excinfo.value)

def test_check_data_value_not_datatype(header_instance):
    """Test that if the value is not one of the allowed datatypes, it returns False."""
    # Using a custom object which is not in the mock datatypes set
    class CustomObject: pass
    
    # Check 'id' which expects an integer
    result = header_instance.check_data("id", CustomObject())
    assert result is False

def test_check_data_type_none_returns_true(header_descriptor_none):
    """Test that if the descriptor type is None, the check always passes (returns True)."""
    header = Header(header_descriptor_none)
    
    # Value can be any type since the type check is bypassed
    assert header.check_data("data", "a string") is True
    assert header.check_data("data", 123) is True
    assert header.check_data("data", None) is True

def test_check_data_value_matches_type(header_instance):
    """Test that the check returns True when the value matches the specified type."""
    
    # Check 'id' (integer)
    assert header_instance.check_data("id", 123) is True
    
    # Check 'name' (string)
    assert header_instance.check_data("name", "Alice") is True

def test_check_data_value_does_not_match_type(header_instance):
    """Test that the check returns False when the value does not match the specified type."""
    
    # Check 'id' (integer), but providing a string
    assert header_instance.check_data("id", "123") is False
    
    # Check 'name' (string), but providing an integer
    assert header_instance.check_data("name", 456) is False

def test_check_data_mixed_types_and_types_allowed(header_instance):
    """Test handling of various allowed types."""
    
    # Temporarily add a float field to the descriptor for a more comprehensive test
    temp_descriptor = header_instance.descriptor.copy()
    temp_descriptor["price"] = {"type": "float", "modifiers": []}
    
    header_temp = Header(temp_descriptor)

    # Test float
    assert header_temp.check_data("price", 19.99) is True
    assert header_temp.check_data("price", 19) is False

    # Test list
    temp_descriptor["items"] = {"type": "list", "modifiers": []}
    header_temp = Header(temp_descriptor)
    assert header_temp.check_data("items", [1, 2]) is True
    assert header_temp.check_data("items", 5) is False

    # Test boolean
    temp_descriptor["is_active"] = {"type": "boolean", "modifiers": []}
    header_temp = Header(temp_descriptor)
    assert header_temp.check_data("is_active", True) is True
    assert header_temp.check_data("is_active", 1) is False # 1 is int, not bool

    # Test None/null
    temp_descriptor["optional"] = {"type": "null", "modifiers": []}
    header_temp = Header(temp_descriptor)
    assert header_temp.check_data("optional", None) is True
    assert header_temp.check_data("optional", "not null") is False
