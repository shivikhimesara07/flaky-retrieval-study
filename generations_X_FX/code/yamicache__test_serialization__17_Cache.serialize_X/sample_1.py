from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_obj_empty():
    """Fixture for an empty cache instance."""
    return Cache()

@pytest.fixture
def cache_obj_populated():
    """Fixture for a cache instance with specific data."""
    c = Cache()
    # Manually populate the internal data store for testing serialization
    c._data_store = {
        "key1": "value1",
        "key2": 123,
        "key3": [1, 2],
        "key4": {"nested": True}
    }
    return c

def test_serialize_empty_cache(cache_obj_empty):
    """Tests serialization and deserialization of an empty cache."""
    # 1. Setup temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 2. Serialize
    cache_obj_empty.serialize(filepath)

    # 3. Verification (File exists and content is valid pickle)
    assert os.path.exists(filepath)

    # 4. Deserialization test (Check round trip integrity)
    new_cache = Cache()
    new_cache.deserialize(filepath)
    assert len(new_cache) == 0
    assert new_cache._data_store == {}

    # 5. Cleanup
    os.unlink(filepath)


def test_serialize_populated_cache(cache_obj_populated):
    """Tests serialization and deserialization of a cache with diverse data."""
    # Store the expected state
    expected_data = cache_obj_populated._data_store.copy()

    # 1. Setup temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 2. Serialize
    cache_obj_populated.serialize(filepath)

    # 3. Verification (File exists)
    assert os.path.exists(filepath)

    # 4. Deserialization test
    new_cache = Cache()
    new_cache.deserialize(filepath)

    # 5. Assert data integrity
    assert len(new_cache) == len(expected_data)
    assert new_cache._data_store == expected_data

    # 6. Cleanup
    os.unlink(filepath)

def test_serialize_with_different_data_types(cache_obj_empty):
    """Tests serialization using complex data types that pickle supports."""
    complex_data = {
        "str": "hello world",
        "int": 12345,
        "float": 3.14159,
        "bool": True,
        "list": [1, "two", 3.0],
        "dict": {"a": 1, "b": 2},
        "None": None
    }
    cache_obj_empty._data_store = complex_data

    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # Serialize
    cache_obj_empty.serialize(filepath)

    # Deserialization
    new_cache = Cache()
    new_cache.deserialize(filepath)

    # Assert
    assert new_cache._data_store == complex_data

    os.unlink(filepath)
