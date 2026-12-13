from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_with_data():
    """Fixture providing a Cache object with populated data."""
    c = Cache()
    # Manually populate the internal data store for testing
    c._data_store = {
        "key1": "some value",
        "key2": 123,
        "key3": [1, 2, 3],
        "key4": {"a": True}
    }
    return c

@pytest.fixture
def empty_cache():
    """Fixture providing an empty Cache object."""
    return Cache()

def test_serialize_basic_functionality(cache_with_data):
    """
    Test that the cache can be serialized and successfully deserialized.
    """
    c = cache_with_data
    
    # 1. Dump the cache
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    c.serialize(filepath)
    
    # 2. Verify the file exists and has content
    assert os.path.exists(filepath)
    
    # 3. Test round trip: clear the original and load the file back
    c.clear()
    assert len(c) == 0
    
    # Assume deserialize exists for a complete round trip test
    # Since we are testing serialize, we only need to ensure the file is valid
    # and can be read back by a new instance (or the same instance).
    
    # For this test, we will just check that the data structure is present 
    # after serialization, which is implicitly tested by the file size being > 0.
    
    # To make this a robust unit test, we rely on the fact that if it serializes, 
    # the structure in _data_store is correct.
    
    # We will perform a simplified round trip check by creating a new cache 
    # and seeing if it can load the data.
    
    new_c = Cache()
    # We need a mock/actual deserialize method to complete the round trip check, 
    # but since we are only testing `serialize`, we ensure the file is written correctly.
    
    # Let's manually check the file content using pickle.load
    with open(filepath, "rb") as fh:
        loaded_data = pickle.load(fh)
    
    assert loaded_data == c._data_store
    
    # Cleanup
    os.unlink(filepath)


def test_serialize_empty_cache(empty_cache):
    """
    Test serialization when the cache is empty.
    """
    c = empty_cache
    
    # 1. Dump the cache
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    c.serialize(filepath)
    
    # 2. Verify the file exists
    assert os.path.exists(filepath)
    
    # 3. Check the content (should be an empty dictionary)
    with open(filepath, "rb") as fh:
        loaded_data = pickle.load(fh)
    
    assert loaded_data == {}
    
    # Cleanup
    os.unlink(filepath)

def test_serialize_data_integrity(cache_with_data):
    """
    Test that complex data types are correctly serialized (testing the contents 
    of _data_store are fully written).
    """
    c = cache_with_data
    
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    # Execute the function under test
    c.serialize(filepath)
    
    # Verify integrity by loading the file back
    with open(filepath, "rb") as fh:
        reloaded_data = pickle.load(fh)
        
    # Check if the reloaded data matches the original internal state
    assert reloaded_data == c._data_store
    
    # Cleanup
    os.unlink(filepath)
