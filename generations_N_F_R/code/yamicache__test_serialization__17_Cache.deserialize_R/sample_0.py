from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

# --- Fixture Setup ---

@pytest.fixture
def cache_instance():
    """Provides a fresh Cache instance."""
    # Using hashing=False for predictable test keys, consistent with existing tests
    return Cache(hashing=False)

@pytest.fixture
def serialized_file(cache_instance):
    """
    A fixture that sets up a cache state and serializes it to a temporary file.
    Returns the filepath.
    """
    # 1. Set up data
    cache_instance._data_store = {
        "key1": 100,
        "key2": "some string data",
        "key3": [1, 2, 3]
    }

    # 2. Create a temporary file
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)

    # 3. Serialize the state
    with open(filepath, "wb") as f:
        pickle.dump(cache_instance._data_store, f)

    return filepath

# --- Test Cases ---

def test_deserialize_successful_load(cache_instance, serialized_file):
    """
    Test that deserialize successfully loads the data store from the file
    and updates the cache instance state.
    """
    # Pre-check: Ensure the cache is empty before deserialization
    assert len(cache_instance) == 0
    assert cache_instance._data_store == {}

    # Action: Deserialize the data
    cache_instance.deserialize(serialized_file)

    # Post-check 1: Check if the internal data store is updated
    assert cache_instance._data_store is not None
    assert len(cache_instance) > 0

    # Post-check 2: Check the content integrity
    expected_data = {"key1": 100, "key2": "some string data", "key3": [1, 2, 3]}
    assert cache_instance._data_store == expected_data
    assert len(cache_instance) == 3

def test_deserialize_empty_cache(cache_instance):
    """
    Test deserializing a file that contains an empty data store.
    """
    # Setup: Create a temporary file containing an empty dict
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)

    with open(filepath, "wb") as f:
        pickle.dump({}, f)

    # Pre-check
    assert len(cache_instance) == 0

    # Action
    cache_instance.deserialize(filepath)

    # Post-check
    assert len(cache_instance) == 0
    assert cache_instance._data_store == {}

    # Cleanup
    os.unlink(filepath)

def test_deserialize_file_not_found(cache_instance):
    """
    Test that deserialize raises a FileNotFoundError if the file doesn't exist.
    """
    non_existent_file = "this_file_does_not_exist_123.cache"

    # Action & Assert
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize(non_existent_file)

def test_deserialize_data_corruption(cache_instance):
    """
    Test that deserialize raises an exception if the file content is corrupt
    or not a valid pickle stream.
    """
    # Setup: Create a temporary file with non-pickle data (e.g., plain text)
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)

    with open(filepath, "w") as f:
        f.write("This is not a pickled dictionary.")

    # Pre-check
    assert len(cache_instance) == 0

    # Action & Assert: pickle.load will likely raise EOFError or UnpicklingError
    with pytest.raises((EOFError, pickle.UnpicklingError)):
        cache_instance.deserialize(filepath)

    # Cleanup
    os.unlink(filepath)
