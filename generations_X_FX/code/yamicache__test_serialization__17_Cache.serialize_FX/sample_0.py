from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_instance():
    """Provides a fresh Cache instance for testing."""
    # Use default settings for simplicity in unit testing
    return Cache()

def test_serialize_round_trip_basic(cache_instance):
    """Tests serialization and deserialization of a basic cache content."""
    
    # 1. Setup data
    cache_instance._data_store = {"key1": "value1", "key2": 123}
    
    # 2. Create temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 3. Serialize
    cache_instance.serialize(filepath)
    
    # 4. Verification (Check file existence and content integrity)
    assert os.path.exists(filepath)
    
    # 5. Deserialize into a new cache instance
    new_cache = Cache()
    new_cache.deserialize(filepath)
    
    # 6. Assert content equality
    assert new_cache._data_store == cache_instance._data_store
    
    # 7. Cleanup
    os.unlink(filepath)

def test_serialize_round_trip_empty_cache(cache_instance):
    """Tests serialization and deserialization when the cache is empty."""
    
    # Ensure the cache is empty
    cache_instance._data_store = {}
    
    # Create temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # Serialize
    cache_instance.serialize(filepath)
    
    # Deserialize into a new cache instance
    new_cache = Cache()
    new_cache.deserialize(filepath)
    
    # Assert content equality
    assert new_cache._data_store == {}
    
    # Cleanup
    os.unlink(filepath)

def test_serialize_round_trip_complex_data(cache_instance):
    """Tests serialization and deserialization of complex, picklable data structures."""
    
    # Data containing lists, dictionaries, and tuples
    complex_data = {
        "list_data": [1, 2, "a", None],
        "dict_data": {"nested": [3, 4]},
        "tuple_data": (5, 6),
        "non_string_key": 99
    }
    cache_instance._data_store = complex_data
    
    # Create temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # Serialize
    cache_instance.serialize(filepath)
    
    # Deserialize into a new cache instance
    new_cache = Cache()
    new_cache.deserialize(filepath)
    
    # Assert content equality
    assert new_cache._data_store == complex_data
    
    # Cleanup
    os.unlink(filepath)

def test_serialize_raises_on_non_picklable_data(cache_instance):
    """
    Tests that serialization fails if the data contains non-picklable objects.
    (We simulate this by trying to pickle an object that shouldn't be pickleable).
    """
    
    # Simulate a complex object that is often not easily picklable (e.g., an open file handle)
    try:
        unpicklable_data = {"bad_data": open("nonexistent_file_for_test.tmp", "r")}
    except TypeError:
        # Skip if the environment already prevents creating the non-picklable object
        pytest.skip("Skipping non-picklable test as environment restricted object creation.")
        return
        
    cache_instance._data_store = unpicklable_data
    
    # Create temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # Expect pickle.dump to raise a TypeError (or similar PicklingError)
    with pytest.raises(TypeError):
        cache_instance.serialize(filepath)
        
    # Cleanup (even if serialization failed, the file might have been partially created)
    if os.path.exists(filepath):
        os.unlink(filepath)
