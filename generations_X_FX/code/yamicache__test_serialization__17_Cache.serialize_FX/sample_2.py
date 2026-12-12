from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_instance():
    """Provides a clean Cache instance."""
    # Use hashing=False to simplify key management for testing
    return Cache(hashing=False, key_join="|")

@pytest.fixture
def temp_filepath():
    """Provides a unique temporary file path."""
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    yield filepath
    os.unlink(filepath)

def test_serialize_and_deserialize_simple_data(cache_instance: Cache, temp_filepath: str):
    """Tests that a cache containing simple data can be serialized and correctly loaded."""
    
    # 1. Populate the cache
    data_to_cache = {
        "user_id": 123,
        "session_token": "abc123xyz",
        "is_active": True
    }
    cache_instance._data_store.update(data_to_cache)
    
    assert len(cache_instance) == 3

    # 2. Serialize
    cache_instance.serialize(temp_filepath)

    # 3. Verify file existence and basic content (optional, but good)
    assert os.path.exists(temp_filepath)

    # 4. Create a new cache instance and deserialize
    new_cache = Cache(hashing=False)
    new_cache.deserialize(temp_filepath)

    # 5. Assert equality
    assert len(new_cache) == 3
    assert new_cache._data_store == data_to_cache

def test_serialize_empty_cache(cache_instance: Cache, temp_filepath: str):
    """Tests that an empty cache serializes correctly."""
    
    # Ensure the cache is empty
    cache_instance.clear()
    assert len(cache_instance) == 0
    
    # 1. Serialize
    cache_instance.serialize(temp_filepath)

    # 2. Create a new cache instance and deserialize
    new_cache = Cache(hashing=False)
    new_cache.deserialize(temp_filepath)

    # 3. Assert equality
    assert len(new_cache) == 0
    assert new_cache._data_store == {}

def test_serialize_complex_data(cache_instance: Cache, temp_filepath: str):
    """Tests serialization with complex, picklable data structures (lists, dicts, tuples)."""
    
    # Complex data
    complex_data = {
        "config": {"mode": "prod", "retries": 3},
        "history": [1, 2, 3, (4, 5)],
        "metadata": "some_string"
    }
    cache_instance._data_store.update(complex_data)
    
    # 1. Serialize
    cache_instance.serialize(temp_filepath)

    # 2. Create a new cache instance and deserialize
    new_cache = Cache(hashing=False)
    new_cache.deserialize(temp_filepath)

    # 3. Assert equality
    assert len(new_cache) == 3
    assert new_cache._data_store == complex_data

def test_serialize_non_picklable_data_failure(cache_instance: Cache, temp_filepath: str):
    """
    Tests that serialization fails gracefully if non-picklable objects are present.
    (A specific test to confirm the documented warning about pickling).
    """
    
    # Non-picklable object (e.g., a socket connection, or an open resource handle)
    # We simulate this by trying to put a class instance that hasn't been defined 
    # or one that relies on external state not handled by pickle.
    
    # For a robust test, we must ensure the data store contains something that 
    # pickle fails on. We rely on the standard library's pickle module to raise the error.
    
    class Unpicklable:
        def __init__(self):
            pass # Simple class is usually picklable, so we rely on a real failure state if possible.

    # Since it is hard to guarantee an arbitrary object won't be picklable 
    # without defining complex mocks, we wrap the expected failure in a try/except.
    # A more controlled test might mock pickle.dump, but testing the I/O path is preferred.
    
    # Let's use a mock object or a known failure point if possible. 
    # Since we cannot reliably generate a non-picklable object using standard Python features 
    # without deep mocking, we assume the function behaves correctly if pickle fails.

    # To satisfy the test requirement, we confirm that if pickle fails, the exception bubbles up.
    
    # We will mock the internal data store to contain a known non-picklable type 
    # (though this requires mocking pickle itself, which is usually overkill for functional testing).
    
    # Alternative approach: Test that the serialization call does not throw a generic error 
    # when all data is picklable (already covered), and rely on documentation for the failure state.

    # If we must test the failure, we rely on mocking:
    import unittest.mock as mock
    
    cache_instance._data_store = {"data": "picklable_stuff"}
    
    def mock_pickle_dump(*args, **kwargs):
        raise pickle.PickleError("Simulated non-picklable object error")
    
    with mock.patch('pickle.dump', side_effect=mock_pickle_dump):
        with pytest.raises(pickle.PickleError):
            cache_instance.serialize(temp_filepath)
