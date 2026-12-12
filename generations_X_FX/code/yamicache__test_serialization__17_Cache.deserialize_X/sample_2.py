from __future__ import print_function
import os
import tempfile
import pytest
import pickle
from yamicache.yamicache import Cache

# Helper fixture to provide a clean Cache instance
@pytest.fixture
def cache_instance():
    # Using default configuration for simplicity
    c = Cache()
    yield c
    # Ensure the cache is cleared after the test if it was modified
    c.clear()

def test_deserialize_valid_cache(cache_instance):
    """
    Tests successful deserialization of a cache containing data.
    """
    # 1. Populate the cache instance
    cache_instance._data_store = {"key_a": 1, "key_b": [2, 3]}
    
    # 2. Create a temporary file and serialize the cache
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    cache_instance.serialize(filepath)

    # 3. Create a new, empty cache instance to test deserialization into
    new_cache = Cache()
    
    # 4. Deserialize the data
    new_cache.deserialize(filepath)

    # 5. Assertions
    assert len(new_cache) == 2
    assert new_cache._data_store == {"key_a": 1, "key_b": [2, 3]}
    
    # 6. Cleanup
    os.unlink(filepath)


def test_deserialize_empty_cache(cache_instance):
    """
    Tests deserialization when the cache file contains no data (empty state).
    """
    # The cache is already empty, serialize it
    
    # 1. Create a temporary file and serialize the cache
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    cache_instance.serialize(filepath)

    # 2. Create a new cache instance
    new_cache = Cache()
    
    # 3. Deserialize the data
    new_cache.deserialize(filepath)

    # 4. Assertions
    assert len(new_cache) == 0
    assert new_cache._data_store == {}
    
    # 5. Cleanup
    os.unlink(filepath)


def test_deserialize_file_not_found(cache_instance):
    """
    Tests that FileNotFoundError is raised if the specified file does not exist.
    """
    non_existent_path = "/path/that/does/not/exist/testfile_12345.dat"
    
    # We expect open() to fail immediately
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize(non_existent_path)


def test_deserialize_corrupted_data(cache_instance):
    """
    Tests that an UnpicklingError is raised if the file contains non-pickle data.
    """
    # 1. Create a temporary file and write garbage data
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    # Write simple text, which is not a pickled structure
    with open(filepath, "w") as fh:
        fh.write("This is definitely not a pickled dictionary.")

    # 2. Attempt deserialization
    with pytest.raises(pickle.UnpicklingError):
        cache_instance.deserialize(filepath)
        
    # 3. Cleanup
    os.unlink(filepath)
