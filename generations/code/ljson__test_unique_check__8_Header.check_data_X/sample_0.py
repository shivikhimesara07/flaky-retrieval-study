import pytest
from ljson.base.generic import Header

# --- MOCKING ENVIRONMENT ---
# Since the original code relies on external modules (datatypes, python_datatype_by_name),
# we mock them to make the test self-contained and runnable.

class DatatypesMock:
    """Mock base class for 'datatypes'."""
    pass
datatypes = DatatypesMock()

# Define concrete types we will test against
class IntegerType(int):
    pass

class StringType(str):
    pass

class ListType(list):
    pass

# Map type names used in the descriptor to the actual Python classes
python_datatype_by_name = {
    "integer": IntegerType,
    "string": StringType,
    "list": ListType,
    "any": object # Mocking 'any' type for flexibility
}

# --- FIXTURES AND SETUP ---

@pytest.fixture
def header_descriptor_basic():
    """A descriptor with type restrictions."""
    return {
        "name": {"type": "string"},
        "age": {"type": "integer"},
        "status": {"type": "list"},
        "flexible_field": {"type": None}
    }

@pytest.fixture
def header_instance(header_descriptor_basic):
    """A fully instantiated Header object."""
    return Header(header_descriptor_basic)

# --- TEST SUITE ---

def test_check_data_key_not_found(header_instance):
    """Test that a KeyError is raised if the key is not in the descriptor."""
    with pytest.raises(KeyError) as e:
        header_instance.check_data("unknown_key", "value")
    
    assert "Unknown key: 'unknown_key'" in str(e.value)

# --- Case: Type is None (No restriction) ---

def test_check_data_type_is_none_returns_true(header_instance):
    """Test that if 'type' is None, validation passes regardless of value."""
    # Use the 'flexible_field' which is defined with type: None
    assert header_instance.check_data("flexible_field", 123) is True
    assert header_instance.check_data("flexible_field", "any string") is True
    assert header_instance.check_data("flexible_field", [1, 2]) is True

# --- Case: Specific Type Restriction ---

def test_check_data_valid_type_returns_true(header_instance):
    """Test that validation passes when the value matches the required type."""
    # Test string
    assert header_instance.check_data("name", StringType("Alice")) is True
    
    # Test integer
    assert header_instance.check_data("age", IntegerType(30)) is True
    
    # Test list
    assert header_instance.check_data("status", ListType()) is True

def test_check_data_invalid_type_returns_false(header_instance):
    """Test that validation fails when the value does not match the required type."""
    # Test string required, but integer provided
    assert header_instance.check_data("name", 123) is False
    
    # Test integer required, but string provided
    assert header_instance.check_data("age", "thirty") is False
    
    # Test list required, but dict provided
    assert header_instance.check_data("status", {}) is False

# --- Edge Case: Basic Datatype Check (Mocking requirements) ---
# NOTE: The original code has `if(not isinstance(value, datatypes)): return False`
# This check runs before type-specific checks. We must ensure our mock setup allows standard types to pass this initial check.

def test_check_data_initial_datatype_check_passes_for_allowed_types(header_instance):
    """
    Test the initial check: `isinstance(value, datatypes)`.
    Since our mock `datatypes` is a base class, we ensure our concrete types inherit from it
    or we simulate that the basic types pass this check.
    """
    # To satisfy the mock check (assuming all valid data must derive from `datatypes`),
    # we must slightly modify our mocked types for the test to run correctly under the constraints.
    
    class MockTypedInt(IntegerType):
        pass
    
    # Re-mapping the mock type to inherit from the mock base
    python_datatype_by_name["integer"] = MockTypedInt
    
    # Test that the initial check passes for a basic type
    assert header_instance.check_data("age", MockTypedInt(42)) is True

def test_check_data_initial_datatype_check_fails_for_unsupported_types(header_instance):
    """
    Test the initial check: `isinstance(value, datatypes)`.
    If we pass a type that doesn't inherit from our mock `datatypes`, it should fail early.
    """
    class UnmockableType:
        pass
        
    # Temporarily override the type definition to use an unsupported type
    original_int_type = python_datatype_by_name["integer"]
    python_datatype_by_name["integer"] = UnmockableType 
    
    # The initial `isinstance(value, datatypes)` check should fail here
    assert header_instance.check_data("age", UnmockableType(1)) is False
    
    # Restore the original type
    python_datatype_by_name["integer"] = original_int_type
