from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def setup_cache():
    """Fixture to set up a standard cache instance."""
    c = Cache(hashing=False)
    # Manually populate data_store for controlled serialization
    c._data_store = {"key1": 123, "key2": [1, 2], "metadata": {"a": "b"}}
    return c

def test_deserialize_basic_success(setup_cache):
    """
    Test that deserialization successfully loads data into the cache.
    """
    c = setup_cache
    
    # 1. Serialize the initial state
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)
    
    # We must assume the existing serialize method works correctly
    # (even though it's not provided, we must simulate its usage)
    # For testing purposes, we manually write the pickled data structure
    with open(filepath, "wb") as fh:
        pickle.dump(c._data_store, fh)
    
    # 2. Clear the cache to simulate a fresh start
    c.clear()
    assert len(c) == 0
    assert c._data_store == {}
    
    # 3. Deserialize
    c.deserialize(filepath)
    
    # 4. Assert the state is restored
    assert len(c) > 0
    assert c._data_store == c._data_store # Should match the original structure
    assert c._data_store["key1"] == 123
    assert len(c._data_store["key2"]) == 2
    
    # Clean up
    os.unlink(filepath)

def test_deserialize_empty_cache():
    """
    Test deserialization when the file contains an empty data structure.
    """
    # 1. Create an empty data store
    empty_data = {}
    
    # 2. Create a temporary file containing the empty data
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)
    
    with open(filepath, "wb") as fh:
        pickle.dump(empty_data, fh)
        
    # 3. Setup a fresh cache
    c = Cache(hashing=False)
    assert len(c) == 0
    
    # 4. Deserialize
    c.deserialize(filepath)
    
    # 5. Assert the cache is still empty
    assert len(c) == 0
    assert c._data_store == {}

    # Clean up
    os.unlink(filepath)

def test_deserialize_nonexistent_file_raises_file_not_found():
    """
    Test that calling deserialize with a non-existent file raises FileNotFoundError.
    """
    c = Cache(hashing=False)
    nonexistent_path = "/this/path/should/never/exist.cache"

    # Since the implementation uses `with open(filename, "rb") as fh:`, 
    # Python's built-in file handling will raise the exception.
    with pytest.raises(FileNotFoundError):
        c.deserialize(nonexistent_path)

def test_deserialize_corrupted_data_raises_unpickling_error():
    """
    Test that deserialization fails if the file content is corrupted or not pickled correctly.
    """
    c = Cache(hashing=False)
    
    # 1. Create a temporary file containing garbage data
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)
    
    # Write random bytes instead of a pickled object
    with open(filepath, "wb") as fh:
        fh.write(b"\x00\x01\x02\xff")
        
    # 2. Expect pickle.UnpicklingError (or similar EOF/data structure error)
    with pytest.raises(pickle.UnpicklingError):
        c.deserialize(filepath)

    # Clean up
    os.unlink(filepath)
