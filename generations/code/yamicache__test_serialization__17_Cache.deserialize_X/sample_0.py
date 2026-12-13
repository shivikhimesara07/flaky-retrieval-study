from __future__ import print_function
import os
import tempfile
import pytest
import pickle
from yamicache.yamicache import Cache

@pytest.fixture
def cache_obj():
    """Provides a fresh Cache instance for testing."""
    return Cache(prefix="testprefix", hashing=False)

@pytest.fixture
def serialized_cache_file(cache_obj):
    """Creates a cache object, populates it, serializes it, and returns the filepath."""
    
    # 1. Populate the cache
    cache_obj._data_store = {"key1": "value1", 123: [1, 2]}
    
    # 2. Create a temporary file path
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)
    
    # 3. Serialize the cache
    with open(filepath, "wb") as f:
        pickle.dump(cache_obj._data_store, f)
        
    return filepath

def test_deserialize_successful_load(cache_obj, serialized_cache_file):
    """Tests that deserialize correctly loads data from a valid serialized file."""
    
    # Ensure the cache is empty before deserialization
    cache_obj.clear()
    assert len(cache_obj) == 0
    
    # Perform deserialization
    cache_obj.deserialize(serialized_cache_file)
    
    # Assertions
    assert len(cache_obj) == 2
    assert cache_obj._data_store == {"key1": "value1", 123: [1, 2]}

def test_deserialize_empty_cache(cache_obj):
    """Tests deserialization when the cache file contains an empty dictionary."""
    
    # 1. Create a temporary file containing an empty pickle dump
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)
    
    with open(filepath, "wb") as f:
        pickle.dump({}, f)
        
    # 2. Deserialization test
    cache_obj.clear()
    cache_obj.deserialize(filepath)
    
    # Assertions
    assert len(cache_obj) == 0
    assert cache_obj._data_store == {}
    
    # Cleanup
    os.unlink(filepath)

def test_deserialize_file_not_found(cache_obj):
    """Tests that deserialization raises FileNotFoundError if the file does not exist."""
    non_existent_path = "/path/to/definitely/not/exist/cachefile.dat"
    
    with pytest.raises(FileNotFoundError):
        cache_obj.deserialize(non_existent_path)

def test_deserialize_corrupted_data(cache_obj):
    """Tests that deserialization raises an exception if the file content is corrupted."""
    
    # 1. Create a temporary file with non-pickle data
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)
    
    # Write random bytes instead of a valid pickle payload
    with open(filepath, "wb") as f:
        f.write(b"This is not a valid pickle file.")
        
    # 2. Deserialization test
    # Pickle usually raises UnpicklingError or EOFError on malformed data
    with pytest.raises((pickle.UnpicklingError, EOFError)):
        cache_obj.deserialize(filepath)
        
    # Cleanup
    os.unlink(filepath)
