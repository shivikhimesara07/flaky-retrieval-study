from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def populated_cache():
    """Fixture providing a Cache object with some data."""
    c = Cache(hashing=False)
    
    # Manually populate the internal data store for predictable testing
    # We are testing serialization, so we simulate the state a cache would be in.
    c._data_store = {
        "key_a": 123,
        "key_b": [1, 2, 3],
        "key_c": {"nested": True}
    }
    return c

def test_serialize_basic_functionality(populated_cache):
    """
    Tests that the cache successfully serializes its internal data structure
    to a file and that the file content is correct.
    """
    c = populated_cache
    
    # 1. Create a temporary file path
    temp_handle, filepath = tempfile.mkstemp(suffix=".pyc")
    os.close(temp_handle)

    # 2. Act: Serialize the cache
    c.serialize(filepath)

    # 3. Assert: Check file existence
    assert os.path.exists(filepath)

    # 4. Assert: Verify content by deserializing the file
    # We must use a new cache instance to ensure we are reading an independent file.
    test_cache = Cache(hashing=False)
    
    with open(filepath, "rb") as fh:
        restored_data = pickle.load(fh)
        
    # Check if the restored data matches the original _data_store
    assert restored_data == c._data_store
    
    # Cleanup
    os.unlink(filepath)


def test_serialize_empty_cache():
    """
    Tests that an empty cache serializes correctly (i.e., dumps an empty dict).
    """
    # 1. Setup: Create an empty cache
    c = Cache(hashing=False)
    
    # 2. Create a temporary file path
    temp_handle, filepath = tempfile.mkstemp(suffix=".pyc")
    os.close(temp_handle)

    # 3. Act: Serialize the cache
    c.serialize(filepath)

    # 4. Assert: Verify content
    test_cache = Cache(hashing=False)
    
    with open(filepath, "rb") as fh:
        restored_data = pickle.load(fh)
        
    assert restored_data == {}
    
    # Cleanup
    os.unlink(filepath)


def test_serialize_with_complex_data_types():
    """
    Tests serialization when the data contains complex, picklable types
    (e.g., sets, custom objects, etc.).
    """
    class MockObject:
        def __init__(self, value):
            self.value = value

    # 1. Setup: Create a cache with complex data
    c = Cache(hashing=False)
    c._data_store = {
        "set_data": {1, 2, 3},
        "object_data": MockObject(99),
        "list_data": [1.1, 2.2],
    }
    
    # 2. Create a temporary file path
    temp_handle, filepath = tempfile.mkstemp(suffix=".pyc")
    os.close(temp_handle)

    # 3. Act: Serialize the cache
    c.serialize(filepath)

    # 4. Assert: Verify content
    test_cache = Cache(hashing=False)
    
    with open(filepath, "rb") as fh:
        restored_data = pickle.load(fh)
        
    # Check if the restored data matches the original
    assert restored_data == c._data_store
    
    # Cleanup
    os.unlink(filepath)
