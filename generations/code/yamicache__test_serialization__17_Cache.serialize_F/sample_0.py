import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

# Fixture to provide a basic cache object
@pytest.fixture
def populated_cache():
    """
    Creates a cache instance with some data in its internal store.
    """
    c = Cache()
    # Manually set the internal state to simulate cached items
    c._data_store = {
        "key1": 123,
        "key_str": "hello world",
        "key_list": [1, 2, 3],
        "key_none": None,
    }
    return c

@pytest.fixture
def empty_cache():
    """
    Creates an empty cache instance.
    """
    return Cache()

def test_serialization_success_and_read_back(populated_cache):
    """
    Test that the cache data is successfully written to a file and can be read back accurately.
    """
    cache = populated_cache
    
    # 1. Setup temp file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 2. Execute the method under test
    cache.serialize(filepath)

    # 3. Verification: Check file existence and content integrity
    assert os.path.exists(filepath)

    # Read the content back using pickle
    with open(filepath, "rb") as fh:
        deserialized_data = pickle.load(fh)

    # Ensure the data structure is correct
    assert isinstance(deserialized_data, dict)
    assert deserialized_data == cache._data_store

    # Clean up
    os.unlink(filepath)

def test_serialization_empty_cache(empty_cache):
    """
    Test serialization when the cache internal store is empty.
    """
    cache = empty_cache
    
    # 1. Setup temp file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 2. Execute the method under test
    cache.serialize(filepath)

    # 3. Verification: Read back and ensure it is empty
    with open(filepath, "rb") as fh:
        deserialized_data = pickle.load(fh)

    assert isinstance(deserialized_data, dict)
    assert len(deserialized_data) == 0

    # Clean up
    os.unlink(filepath)

def test_serialization_file_handling(populated_cache):
    """
    Test that serialization fails if the target filename is invalid or inaccessible (permissions).
    """
    cache = populated_cache
    
    # Use a known inaccessible path (e.g., root directory on some systems, or a reserved name)
    # We will use a path that is highly likely to fail writing to
    invalid_filepath = "/dev/null/nonexistent_file.pkl"

    # This test relies on OS behavior, so we assert that an IOError/PermissionError occurs
    with pytest.raises((IOError, OSError, PermissionError)):
        cache.serialize(invalid_filepath)

def test_serialization_data_type_integrity(populated_cache):
    """
    Test that the serialized object retains its internal structure type (dict)
    and not just raw bytes.
    """
    cache = populated_cache
    
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    cache.serialize(filepath)

    # Read the file
    with open(filepath, "rb") as fh:
        deserialized_data = pickle.load(fh)

    # The internal store should always be a dictionary
    assert isinstance(deserialized_data, dict)
    
    os.unlink(filepath)
