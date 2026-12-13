import pytest
from ljson.base.generic import Header
from typing import Tuple, Dict, Any

# --- Mocking necessary external dependencies ---
# In a real project, these would be imported from sibling modules.
# We must define them here so the Header.check_data method can execute.

# 1. Define standard Python types we might use in the descriptor
TYPE_STR = str
TYPE_INT = int
TYPE_FLOAT = float
TYPE_BOOL = bool

# 2. Mock datatypes (used in the isinstance check)
# This is usually a tuple of allowed types.
mock_datatypes = (TYPE_STR, TYPE_INT, TYPE_FLOAT, TYPE_BOOL)

# 3. Mock python_datatype_by_name (used in the final type check)
# Maps string names to actual types.
mock_python_datatype_by_name: Dict[str, type] = {
    "string": TYPE_STR,
    "integer": TYPE_INT,
    "float": TYPE_FLOAT,
    "boolean": TYPE_BOOL
}

# Patching the global context needed by Header.check_data
# We use monkeypatch to ensure the tests run in a consistent environment
def setup_header(descriptor: Dict[str, Any], key: str) -> Header:
    """Helper function to instantiate Header with a specific key structure."""
    # Create a copy to avoid modification side effects between tests
    desc_copy = dict(descriptor)
    
    # We must ensure the Header constructor runs correctly (which deletes "__type__")
    h = Header(desc_copy)
    return h

# --- Test Cases ---

# Base descriptor structure for common use
base_descriptor = {
    "id": {"type": "integer"},
    "name": {"type": "string"},
    "age": {"type": "integer"},
    "is_active": {"type": "boolean"},
    "comment": {"type": None} # No specific type required
}

def test_check_data_unknown_key_raises_keyerror():
    """
    Test Case 1: Check that a KeyError is raised if the key is not in the descriptor.
    """
    header = setup_header(base_descriptor, "nonexistent")
    
    # Test with a key that is not defined in base_descriptor
    with pytest.raises(KeyError) as excinfo:
        header.check_data("unknown_field", "some value")
    
    assert "Unknown key: 'unknown_field'" in str(excinfo.value)


def test_check_data_value_not_in_datatypes_returns_false():
    """
    Test Case 2: Check that if the value itself is not one of the allowed base datatypes, 
    it returns False, regardless of the specified type in the descriptor.
    (e.g., passing a list when the descriptor only allows primitives).
    """
    header = setup_header(base_descriptor, "id")
    
    # The descriptor expects an integer (which is in mock_datatypes).
    # We pass a list, which is not in mock_datatypes.
    result = header.check_data("id", [1, 2])
    
    assert result is False


def test_check_data_type_is_none_returns_true():
    """
    Test Case 3: Check that if the descriptor specifies type=None, it passes the type check.
    """
    header = setup_header(base_descriptor, "comment")
    
    # The descriptor for 'comment' has {"type": None}.
    # We pass a value of any type (e.g., an integer).
    result = header.check_data("comment", 12345)
    
    assert result is True


def test_check_data_specific_type_matches_success():
    """
    Test Case 4: Check a successful type match (e.g., 'name' is a string).
    """
    header = setup_header(base_descriptor, "name")
    
    # Check 'name' which is defined as "string".
    result = header.check_data("name", "Alice")
    
    assert result is True


def test_check_data_specific_type_mismatch_failure():
    """
    Test Case 5: Check a failed type match (e.g., passing an integer where a string is expected).
    """
    header = setup_header(base_descriptor, "name")
    
    # Check 'name' which is defined as "string". We pass an integer.
    result = header.check_data("name", 123)
    
    assert result is False


def test_check_data_different_types_success():
    """
    Test Case 6: Test different types for success (Integer/Integer).
    """
    header = setup_header(base_descriptor, "id")
    
    # Check 'id' which is defined as "integer".
    result = header.check_data("id", 42)
    
    assert result is True


def test_check_data_edge_case_boolean_match():
    """
    Test Case 7: Test the boolean type match.
    """
    header = setup_header(base_descriptor, "is_active")
    
    # Check 'is_active' which is defined as "boolean".
    result = header.check_data("is_active", False)
    
    assert result is True
