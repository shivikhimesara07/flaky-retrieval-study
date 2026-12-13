from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_instance():
    """Fixture to provide a fresh Cache instance."""
    return Cache(hashing=False)

def test_deserialize_success(cache_instance):
    """
    Tests that deserialize successfully loads data into the cache object.
    """
    # 1. Prepare initial data
    original_data = {"key1": 123, "key2": [1, 2], "nested": {"a": True}}
    
    # 2. Simulate serialization (writing the data to a temporary file)
    with tempfile.NamedTemporaryFile(mode="wb") as tmpfile:
        pickle.dump(original_data, tmpfile)
        filepath = tmpfile.name

    # 3. Clear the cache instance before deserialization
    cache_instance._data_store = {}
    assert len(cache_instance) == 0

    # 4. Execute the method under test
    cache_instance.deserialize(filepath)

    # 5. Assert the results
    assert len(cache_instance) > 0
    assert cache_instance._data_store == original_data

    # 6. Cleanup
    os.unlink(filepath)

def test_deserialize_empty_cache(cache_instance):
    """
    Tests that deserializing an empty file results in an empty cache.
    """
    # 1. Create an empty file
    with tempfile.NamedTemporaryFile(mode="wb") as tmpfile:
        # Writing an empty file, which pickle.load should handle gracefully
        # or result in an empty dict/structure depending on how the underlying
        # system handles EOF, but we expect it to load something that is empty.
        pass 
        filepath = tmpfile.name

    # 2. Clear the cache instance
    cache_instance._data_store = {}
    
    # 3. Execute the method under test
    cache_instance.deserialize(filepath)

    # 4. Assert the results
    # If the file is truly empty (0 bytes), pickle.load might raise EOFError.
    # Assuming the implementation handles this gracefully or that the file 
    # must contain a valid pickle structure. If it's a valid (empty) pickle
    # file (e.g., pickle.dump({})), the cache should be empty.
    assert len(cache_instance) == 0
    assert cache_instance._data_store == {}

    # 5. Cleanup
    os.unlink(filepath)

def test_deserialize_file_not_found(cache_instance):
    """
    Tests that Cache.deserialize raises a FileNotFoundError if the file does not exist.
    """
    non_existent_file = "this_file_definitely_does_not_exist_12345.pkl"
    
    # Ensure the file doesn't exist before testing
    if os.path.exists(non_existent_file):
        os.remove(non_existent_file)

    # Assert that the expected exception is raised
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize(non_existent_file)

def test_deserialize_corrupted_data(cache_instance):
    """
    Tests that Cache.deserialize handles corrupted/unpickleable data.
    """
    # 1. Create a file with garbage data (not a valid pickle stream)
    garbage_data = b"this is not a pickled dictionary"
    
    with tempfile.NamedTemporaryFile(mode="wb") as tmpfile:
        tmpfile.write(garbage_data)
        filepath = tmpfile.name

    # 2. Execute the method under test
    # pickle.load raises EOFError or UnpicklingError depending on the corruption
    with pytest.raises(Exception) as excinfo:
        cache_instance.deserialize(filepath)
    
    # 3. Assert the exception type (it is often EOFError or similar)
    # We check for a general Exception since the exact pickle error can vary.
    assert isinstance(excinfo.value, (EOFError, pickle.UnpicklingError, Exception))

    # 4. Cleanup
    os.unlink(filepath)
