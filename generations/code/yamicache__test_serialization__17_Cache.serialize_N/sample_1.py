import pytest
import pickle
import tempfile
import os
from yamicache.yamicache import Cache

def test_serialize_basic_functionality():
    """
    Tests that the cache successfully serializes a populated dictionary
    to a file and that the data can be recovered correctly.
    """
    # Setup: Create a cache instance
    cache = Cache()
    
    # Manually populate the internal data store for testing
    test_data = {
        "user_id": 101,
        "session_data": {"token": "xyz123"},
        "is_active": True
    }
    cache._data_store = test_data

    # Use a temporary file
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as tmpfile:
        temp_filename = tmpfile.name

    # Act: Serialize the cache
    cache.serialize(temp_filename)

    # Assert 1: Check if the file exists and is non-empty
    assert os.path.exists(temp_filename)
    assert os.path.getsize(temp_filename) > 0

    # Assert 2: Verify the contents by deserializing
    with open(temp_filename, "rb") as fh:
        loaded_data = pickle.load(fh)

    assert loaded_data == test_data
    
    # Cleanup
    os.remove(temp_filename)

def test_serialize_empty_cache():
    """
    Tests that the cache successfully serializes an empty dictionary.
    """
    # Setup: Create a cache instance with an empty internal store
    cache = Cache()
    # _data_store is initialized as {}, which is correct for a new cache
    
    # Use a temporary file
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as tmpfile:
        temp_filename = tmpfile.name

    # Act: Serialize the cache
    cache.serialize(temp_filename)

    # Assert 1: Verify the contents by deserializing
    with open(temp_filename, "rb") as fh:
        loaded_data = pickle.load(fh)

    assert loaded_data == {}

    # Cleanup
    os.remove(temp_filename)

def test_serialize_with_complex_data_types():
    """
    Tests serialization when the cache contains lists, tuples, and complex types.
    """
    cache = Cache()
    complex_data = {
        "list_data": [1, 2, 3, "a"],
        "tuple_data": (1, "b"),
        "none_value": None
    }
    cache._data_store = complex_data
    
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as tmpfile:
        temp_filename = tmpfile.name

    # Act
    cache.serialize(temp_filename)

    # Assert 1: Verify the contents by deserializing
    with open(temp_filename, "rb") as fh:
        loaded_data = pickle.load(fh)

    assert loaded_data == complex_data
    
    # Cleanup
    os.remove(temp_filename)

def test_serialize_file_not_found_on_read_after_test():
    """
    A safety check to ensure the cleanup mechanism works, 
    though this doesn't test the core serialization logic itself.
    """
    cache = Cache()
    
    temp_filename = "non_existent_file_to_test_cleanup.tmp"

    # Ensure the file does not exist initially
    assert not os.path.exists(temp_filename)

    # Act: Serialize (which should create the file)
    cache._data_store = {"test": 1}
    cache.serialize(temp_filename)

    # Cleanup (this is the critical step for this test)
    os.remove(temp_filename)

    # Assert: The file is gone
    assert not os.path.exists(temp_filename)
