from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_obj():
    """Provides a clean Cache instance for testing."""
    return Cache(prefix="test", hashing=False)

def test_deserialize_success(cache_obj):
    """Tests that deserialize successfully loads data from a pickled file."""
    # 1. Setup: Populate the cache and serialize it
    
    # Manually populate data (simulating cache population)
    original_data = {"key1": "value1", "key2": 123, "test_list": [1, 2]}
    cache_obj._data_store = original_data
    
    # Create temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # Serialize the current state
    with open(filepath, "wb") as fh:
        pickle.dump(cache_obj._data_store, fh)

    # 2. Execution: Clear the cache and deserialize
    
    # Ensure the cache starts empty before loading
    cache_obj.clear()
    assert len(cache_obj) == 0
    assert cache_obj._data_store == {}

    cache_obj.deserialize(filepath)

    # 3. Verification
    assert len(cache_obj) > 0
    assert cache_obj._data_store == original_data
    
    # Cleanup
    os.unlink(filepath)


def test_deserialize_non_existent_file(cache_obj):
    """Tests that deserialize raises FileNotFoundError if the file does not exist."""
    non_existent_path = "/path/to/definitely/not/exist/cachefile.pkl"
    
    # Ensure the cache is clean before the test
    cache_obj.clear()
    
    with pytest.raises(FileNotFoundError):
        cache_obj.deserialize(non_existent_path)
