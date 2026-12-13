from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_instance():
    """Fixture providing a fresh Cache instance for testing."""
    return Cache()

def serialize_cache(cache: Cache, filepath: str):
    """Helper function to dump the current internal state of the cache to a file."""
    with open(filepath, "wb") as fh:
        pickle.dump(cache._data_store, fh)

def test_deserialize_success(cache_instance: Cache):
    """Tests successful deserialization of valid data."""
    # 1. Setup: Populate the cache
    original_data = {
        "key1": "value1",
        "key2": 12345,
        "list_data": [1, 2, 3],
        "nested": {"a": "b"}
    }
    cache_instance._data_store = original_data.copy()

    # 2. Preparation: Create a temporary file and serialize
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        filepath = tmp.name
    
    serialize_cache(cache_instance, filepath)

    # 3. Execution: Clear the cache and deserialize
    cache_instance.clear()
    cache_instance.deserialize(filepath)

    # 4. Assertions
    assert len(cache_instance) == len(original_data)
    assert cache_instance._data_store == original_data

    # Cleanup
    os.unlink(filepath)


def test_deserialize_empty_cache(cache_instance: Cache):
    """Tests successful deserialization of an empty cache."""
    # 1. Setup: Cache is already empty
    original_data = {}

    # 2. Preparation: Create a temporary file and serialize
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        filepath = tmp.name
    
    serialize_cache(cache_instance, filepath)

    # 3. Execution: Clear the cache and deserialize
    cache_instance.clear()
    cache_instance.deserialize(filepath)

    # 4. Assertions
    assert len(cache_instance) == 0
    assert cache_instance._data_store == original_data

    # Cleanup
    os.unlink(filepath)


def test_deserialize_file_not_found(cache_instance: Cache):
    """Tests that deserialization raises FileNotFoundError for non-existent files."""
    non_existent_filepath = "/tmp/this_file_definitely_does_not_exist_abcxyz.dat"
    
    # Assert that the open() call inside deserialize raises FileNotFoundError
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize(non_existent_filepath)


def test_deserialize_corrupted_data(cache_instance: Cache):
    """Tests that deserialization raises UnpicklingError for non-pickle data."""
    
    # 1. Preparation: Create a temporary file with junk data
    # Writing bytes that are not a valid pickle format
    junk_data = b"This is not serialized data!"
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        filepath = tmp.name
        tmp.write(junk_data)
    
    # 2. Execution & Assertion: Deserialize should fail
    with pytest.raises(pickle.UnpicklingError):
        cache_instance.deserialize(filepath)

    # Cleanup
    os.unlink(filepath)
