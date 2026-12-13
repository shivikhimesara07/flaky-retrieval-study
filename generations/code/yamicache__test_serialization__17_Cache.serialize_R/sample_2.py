import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

def setup_cache(data_store):
    """Helper function to set up a Cache instance with specific data."""
    c = Cache()
    c._data_store = data_store
    return c

def test_serialize_basic_success():
    """Test that serialization successfully writes and can be read back."""
    # 1. Setup cache and data
    test_data = {
        "key1": 123,
        "key2": "some_string",
        "list_key": [1, 2, 3],
        "dict_key": {"a": "b"}
    }
    cache = setup_cache(test_data)

    # 2. Setup temporary file
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as tmpfile:
        filepath = tmpfile.name

    # 3. Action: Serialize
    cache.serialize(filepath)

    # 4. Verification: Read back and compare
    with open(filepath, "rb") as fh:
        loaded_data = pickle.load(fh)

    assert loaded_data == test_data
    
    # 5. Cleanup
    os.unlink(filepath)

def test_serialize_empty_cache():
    """Test that serializing an empty cache results in a valid, empty file."""
    # 1. Setup cache
    cache = setup_cache({})

    # 2. Setup temporary file
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as tmpfile:
        filepath = tmpfile.name

    # 3. Action: Serialize
    cache.serialize(filepath)

    # 4. Verification: Read back and ensure it is empty
    with open(filepath, "rb") as fh:
        loaded_data = pickle.load(fh)

    assert loaded_data == {}

    # 5. Cleanup
    os.unlink(filepath)

def test_serialize_complex_data():
    """Test serialization with complex, nested data structures."""
    # 1. Setup cache and complex data
    test_data = {
        "level1": [
            {"id": 1, "value": 42},
            {"id": 2, "value": None}
        ],
        "deep": {
            "a": {
                "b": [True, False]
            }
        }
    }
    cache = setup_cache(test_data)

    # 2. Setup temporary file
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as tmpfile:
        filepath = tmpfile.name

    # 3. Action: Serialize
    cache.serialize(filepath)

    # 4. Verification: Read back and compare
    with open(filepath, "rb") as fh:
        loaded_data = pickle.load(fh)

    assert loaded_data == test_data

    # 5. Cleanup
    os.unlink(filepath)

def test_serialize_unpicklable_data_raises_error():
    """
    Test that serialization fails gracefully (raises exception) if the internal
    data structure contains objects that Python's pickle cannot serialize.
    """
    # 1. Setup cache with an unpicklable object (like a generator or connection)
    # We use a generator object as it is not reliably pickled.
    unpicklable_data = {"bad_key": (i for i in range(1))}
    cache = setup_cache(unpicklable_data)

    # 2. Setup temporary file (we don't need it to exist, we test the dump itself)
    filepath = "/tmp/non_existent_file_for_test_fail" 

    # 3. Action & Verification: Expect a pickle-related exception (TypeError is common)
    with pytest.raises(TypeError):
        # The error will occur during pickle.dump
        cache.serialize(filepath)

    # 4. Cleanup (though the file shouldn't have been created)
    if os.path.exists(filepath):
        os.unlink(filepath)

def test_serialize_file_io_error():
    """
    Test behavior when the file cannot be opened for writing (e.g., permission denied).
    Note: This is OS-dependent, but we simulate a protected path.
    """
    cache = Cache()
    cache._data_store = {"test": 1}
    
    # Use a path that is likely protected or restricted
    protected_path = "/root/test_protected.bin" 

    # We expect a PermissionError (or OSError)
    with pytest.raises((PermissionError, OSError)):
        cache.serialize(protected_path)
