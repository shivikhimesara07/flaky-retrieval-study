import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_instance():
    """Fixture providing a fresh Cache instance."""
    return Cache()

def create_serialized_file(cache: Cache, filepath: str):
    """Helper function to serialize a cache object to a file."""
    cache.serialize(filepath)

def test_deserialize_successful_load(cache_instance: Cache):
    """
    Test that Cache.deserialize successfully loads data from a file
    and updates the internal state.
    """
    # 1. Setup initial data
    test_data = {"key1": "value1", "count": 42}
    cache_instance._data_store = test_data.copy()

    # 2. Serialize the data
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    # Manually ensure the cache state is correct before serialization
    cache_instance.serialize(filepath)

    # 3. Prepare a new, empty cache instance to act as the loader
    new_cache = Cache()
    assert new_cache._data_store == {}

    # 4. Act: Deserialize into the new cache
    new_cache.deserialize(filepath)

    # 5. Assert: Check if the data was loaded correctly
    assert new_cache._data_store == test_data
    assert len(new_cache) == 2

    # Cleanup
    os.unlink(filepath)

def test_deserialize_empty_file(cache_instance: Cache):
    """
    Test deserialization when the file is created but contains no data
    (or is empty).
    """
    # 1. Setup: Create an empty file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    # Ensure the file is empty
    with open(filepath, "wb") as f:
        pass 

    # 2. Setup target cache
    new_cache = Cache()

    # 3. Act & Assert: Reading an empty file using pickle.load() often
    # raises EOFError, which is the expected behavior for corrupt/empty cache files.
    with pytest.raises(EOFError):
        new_cache.deserialize(filepath)

    # Cleanup
    os.unlink(filepath)


def test_deserialize_file_not_found(cache_instance: Cache):
    """
    Test that deserialization raises FileNotFoundError if the file does not exist.
    """
    non_existent_file = "definitely_does_not_exist_12345.cache"
    
    new_cache = Cache()

    # Act & Assert
    with pytest.raises(FileNotFoundError):
        new_cache.deserialize(non_existent_file)

def test_deserialize_data_integrity_large_load(cache_instance: Cache):
    """
    Test that deserialization handles complex and larger data structures correctly.
    """
    # 1. Setup complex data
    complex_data = {
        "a": [1, 2, 3],
        "b": {"nested": True, "value": 99},
        "c": b'some bytes',
        "d": 3.14159
    }
    
    # 2. Serialize the data
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    # Ensure the cache state is correct before serialization
    cache_instance._data_store = complex_data
    cache_instance.serialize(filepath)

    # 3. Prepare a new cache instance to act as the loader
    new_cache = Cache()
    assert new_cache._data_store == {}

    # 4. Act: Deserialize
    new_cache.deserialize(filepath)

    # 5. Assert: Check if the data was loaded correctly
    assert new_cache._data_store == complex_data
    
    # Cleanup
    os.unlink(filepath)
