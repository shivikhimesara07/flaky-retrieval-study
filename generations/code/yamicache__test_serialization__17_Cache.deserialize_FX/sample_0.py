from __future__ import print_function
import os
import sys
import tempfile
import pytest
import pickle
from yamicache.yamicache import Cache

# Fixture to provide a fresh Cache instance for each test
@pytest.fixture
def cache_obj():
    # Initialize Cache object
    return Cache(prefix="test", hashing=False, debug=False)

def test_deserialize_success(cache_obj):
    """
    Tests successful deserialization of valid cache data.
    """
    # 1. Setup: Populate the cache
    cache_obj['key1'] = 'value1'
    cache_obj['key2'] = 123
    
    orig_data = cache_obj._data_store.copy()

    # 2. Create a temporary file and serialize the data
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        filepath = tmp.name
    
    # Serialize the current state to the file
    cache_obj.serialize(filepath)
    
    # 3. Test: Use a new cache instance or clear the current one and deserialize
    
    # Use a new cache instance to ensure isolation
    new_cache = Cache(prefix="test", hashing=False, debug=False)
    
    # Sanity check before deserializing
    assert len(new_cache) == 0
    
    # Deserialization action
    new_cache.deserialize(filepath)
    
    # 4. Assertion
    assert len(new_cache) == len(orig_data)
    assert new_cache._data_store == orig_data

    # 5. Cleanup
    os.unlink(filepath)


def test_deserialize_empty_cache(cache_obj):
    """
    Tests deserializing from a file that was serialized from an empty cache.
    """
    # 1. Setup: Cache is currently empty
    assert len(cache_obj) == 0
    
    # 2. Create a temporary file and serialize the empty data
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        filepath = tmp.name
    
    cache_obj.serialize(filepath)
    
    # 3. Test: Deserialize into a fresh cache
    new_cache = Cache(prefix="test", hashing=False, debug=False)
    new_cache.deserialize(filepath)
    
    # 4. Assertion
    assert len(new_cache) == 0
    assert new_cache._data_store == {}

    # 5. Cleanup
    os.unlink(filepath)


def test_deserialize_file_not_found(cache_obj):
    """
    Tests that deserialization raises FileNotFoundError if the file does not exist.
    """
    non_existent_path = "/path/to/definitely/not/exist/cache.dat"
    
    # We expect open() to raise FileNotFoundError
    with pytest.raises(FileNotFoundError):
        cache_obj.deserialize(non_existent_path)

def test_deserialize_corrupted_data(cache_obj):
    """
    Tests that deserialization raises an error (like pickle.UnpicklingError)
    if the file content is not valid pickled data.
    """
    # 1. Create a temporary file containing invalid data (e.g., plain text)
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
        filepath = tmp.name
        tmp.write("This is not pickled data")
        
    # 2. Test: Deserialization should fail
    # Pickle typically raises UnpicklingError or EOFError on bad data
    with pytest.raises((pickle.UnpicklingError, EOFError)):
        cache_obj.deserialize(filepath)

    # 3. Cleanup
    os.unlink(filepath)
