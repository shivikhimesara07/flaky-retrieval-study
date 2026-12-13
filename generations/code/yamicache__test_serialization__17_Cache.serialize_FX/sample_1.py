from __future__ import print_function
import os
import tempfile
import pytest
import pickle
from yamicache.yamicache import Cache

@pytest.fixture
def cache_obj():
    """Fixture to provide a fresh Cache instance."""
    # Using default settings for simplicity in testing serialization
    return Cache()

def test_serialization_and_deserialization_standard(cache_obj):
    """
    Tests basic serialization and ensures data integrity after round-trip.
    """
    # 1. Populate the cache
    test_data = {
        "key1": 123,
        "key2": "hello world",
        "key3": [1, 2, 3],
        "key4": {"a": 1, "b": 2}
    }
    cache_obj._data_store = test_data.copy()

    # 2. Setup temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 3. Serialize
    cache_obj.serialize(filepath)

    # 4. Verify data is saved (optional check)
    with open(filepath, "rb") as fh:
        loaded_data = pickle.load(fh)
    
    assert loaded_data == test_data

    # 5. Clear the original cache
    cache_obj.clear()
    assert len(cache_obj) == 0

    # 6. Deserialize
    new_cache = Cache()
    new_cache.deserialize(filepath)

    # 7. Assert integrity
    assert len(new_cache) == len(test_data)
    assert new_cache._data_store == test_data

    # 8. Cleanup
    os.unlink(filepath)

def test_serialization_empty_cache(cache_obj):
    """
    Tests serialization when the cache is empty.
    """
    # 1. Setup temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 2. Serialize (empty cache_obj._data_store is {})
    cache_obj.serialize(filepath)

    # 3. Clear and Deserialize
    cache_obj.clear()
    new_cache = Cache()
    new_cache.deserialize(filepath)

    # 4. Assert integrity
    assert len(new_cache) == 0
    assert new_cache._data_store == {}

    # 5. Cleanup
    os.unlink(filepath)

def test_serialization_complex_picklable_objects(cache_obj):
    """
    Tests serialization of objects that are picklable (e.g., datetime objects).
    """
    import datetime
    
    # Create a picklable object
    complex_data = {
        "timestamp": datetime.datetime.now(),
        "list_of_objects": [1, 2],
        "nested_dict": {"x": datetime.date(2023, 1, 1)}
    }
    cache_obj._data_store = complex_data.copy()

    # 1. Setup temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 2. Serialize
    cache_obj.serialize(filepath)

    # 3. Clear and Deserialize
    cache_obj.clear()
    new_cache = Cache()
    new_cache.deserialize(filepath)

    # 4. Assert integrity
    assert len(new_cache) == len(complex_data)
    assert new_cache._data_store == complex_data

    # 5. Cleanup
    os.unlink(filepath)
