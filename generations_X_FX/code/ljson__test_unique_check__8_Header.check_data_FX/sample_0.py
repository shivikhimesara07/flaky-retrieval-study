import pytest
import copy
from ljson.base.generic import Header

# ============================================================================
# MOCKING ENVIRONMENT DEPENDENCIES
# Since datatypes and python_datatype_by_name are not provided, we define
# simplified mocks to allow the tests to run and verify logic flow.
# ============================================================================

# Define the valid types allowed by the system (mimics `datatypes`)
datatypes = (int, str, float, bool, dict)

# Define the mapping from type string to actual Python class (mimics `python_datatype_by_name`)
python_datatype_by_name = {
    "int": int,
    "str": str,
    "float": float,
    "bool": bool,
    "dict": dict
}

# ============================================================================
# TEST FIXTURES AND SETUP
# ============================================================================

@pytest.fixture
def header_descriptor_int():
    """Descriptor setup for an integer field."""
    return {"age": {"type": "int", "modifiers": []}}

@pytest.fixture
def header_descriptor_optional():
    """Descriptor setup for an optional field (no type specified)."""
    return {"name": {"type": None, "modifiers": []}}

@pytest.fixture
def header_descriptor_mixed():
    """Descriptor setup for multiple field types."""
    return {
        "id": {"type": "int", "modifiers": []},
        "name": {"type": "str", "modifiers": []},
        "status": {"type": None, "modifiers": []},
        "score": {"type": "float", "modifiers": []}
    }

# ============================================================================
# UNIT TESTS FOR HEADER.check_data
# ============================================================================

def test_check_data_unknown_key_raises_keyerror(header_descriptor_int):
    """
    Test that checking an unknown key raises a KeyError.
    """
    header = Header(header_descriptor_int)
    
    with pytest.raises(KeyError) as excinfo:
        header.check_data("unknown_field", 10)
    
    assert "Unknown key: 'unknown_field'" in str(excinfo.value)


def test_check_data_value_not_in_datatypes_returns_false(header_descriptor_int):
    """
    Test that if the value is not an instance of allowed datatypes, check_data returns False.
    """
    header = Header(header_descriptor_int)
    
    # We check the 'age' field (expected type: int)
    # We provide a list, which is not in our mock `datatypes`.
    result = header.check_data("age", [1, 2])
    
    assert result is False


def test_check_data_optional_field_passes(header_descriptor_optional):
    """
    Test that fields with type=None (optional) always pass the check, regardless of value.
    """
    header = Header(header_descriptor_optional)
    
    # Value is an integer (which is fine for the value itself, but the type check should succeed based on descriptor)
    result = header.check_data("name", 123) 
    
    assert result is True


def test_check_data_correct_type_passes(header_descriptor_int):
    """
    Test that a value matching the specified type returns True.
    """
    header = Header(header_descriptor_int)
    
    # Correct type: int
    result = header.check_data("age", 42)
    
    assert result is True


def test_check_data_incorrect_type_returns_false(header_descriptor_int):
    """
    Test that a value of a different type returns False.
    """
    header = Header(header_descriptor_int)
    
    # Incorrect type: str instead of int
    result = header.check_data("age", "forty-two")
    
    assert result is False


def test_check_data_multiple_types_success(header_descriptor_mixed):
    """
    Test successful validation across multiple different data types.
    """
    header = Header(header_descriptor_mixed)
    
    # 1. Int
    assert header.check_data("id", 1) is True
    
    # 2. String
    assert header.check_data("name", "Alice") is True
    
    # 3. Optional (Passes regardless of type)
    assert header.check_data("status", 999) is True
    
    # 4. Float
    assert header.check_data("score", 3.14) is True


def test_check_data_multiple_types_failure(header_descriptor_mixed):
    """
    Test failure validation across multiple different data types.
    """
    header = Header(header_descriptor_mixed)
    
    # 1. Int failure (using float)
    assert header.check_data("id", 1.5) is False
    
    # 2. String failure (using int)
    assert header.check_data("name", 123) is False
    
    # 3. Float failure (using int)
    assert header.check_data("score", 5) is False
