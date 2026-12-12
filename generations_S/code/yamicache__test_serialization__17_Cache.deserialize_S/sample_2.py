import pytest
import pickle
import os
import collections.abc
from yamicache.yamicache import Cache

# Helper function to create a mock serialized file
def create_mock_file(tmp_path, data):
    """Serializes data and writes it to a temporary file."""
    filename = tmp_path / "cache_file.dat"
    with open(filename, "wb") as f:
        pickle.dump(data, f)
    return filename

def test_deserialize_success_basic(tmp_path):
    """Test successful deserialization of a simple dictionary structure."""
    # 1. Setup: Create data and serialize it
    expected_data = {"key1": "value1", "key2": 42}
    filename = create_mock_file(tmp_path, expected_data)

    # 2. Initialize cache (must be a fresh object)
    cache = Cache()

    # 3. Execute
    cache.deserialize(str(filename))

    # 4. Assert
    assert cache._data_store == expected_data
    assert len(cache) == 2

def test_deserialize_success_empty_data(tmp_path):
    """Test successful deserialization of an empty dictionary."""
    # 1. Setup: Create empty data
    expected_data = {}
    filename = create_mock_file(tmp_path, expected_data)

    # 2. Initialize cache
    cache = Cache()

    # 3. Execute
    cache.deserialize(str(filename))

    # 4. Assert
    assert cache._data_store == expected_data
    assert len(cache) == 0

def test_deserialize_success_complex_structure(tmp_path):
    """Test deserialization of a complex structure (e.g., nested dicts)."""
    # 1. Setup: Create complex data
    expected_data = {
        "metadata": {"version": 1, "timestamp": 1678886400},
        "items": [1, 2, 3]
    }
    filename = create_mock_file(tmp_path, expected_data)

    # 2. Initialize cache
    cache = Cache()

    # 3. Execute
    cache.deserialize(str(filename))

    # 4. Assert
    assert cache._data_store == expected_data
    # Note: len(cache) behavior is dependent on how the cache structure
    # was defined, but we verify the internal data store is correct.
    assert isinstance(cache._data_store, dict)

def test_deserialize_file_not_found(tmp_path):
    """Test handling of FileNotFoundError."""
    # Use a filename that definitely does not exist
    non_existent_filename = tmp_path / "missing.dat"

    cache = Cache()

    # Assert that the expected exception is raised
    with pytest.raises(FileNotFoundError):
        cache.deserialize(str(non_existent_filename))

    # Ensure the cache state remains unchanged (it should remain empty)
    assert len(cache) == 0
    assert cache._data_store == {}

def test_deserialize_corrupt_data(tmp_path):
    """Test handling of corrupted data (incomplete pickle stream)."""
    # 1. Setup: Create a file that is not a complete pickle dump
    filename = tmp_path / "corrupt.dat"
    # Write only a partial bytes object
    with open(filename, "wb") as f:
        f.write(b'\x80\x04\x95\x0f\x00')

    cache = Cache()

    # 2. Execute and Assert that EOFError (or related UnpicklingError) is raised
    # Python's pickle.load usually raises EOFError for incomplete streams.
    with pytest.raises((EOFError, pickle.UnpicklingError)):
        cache.deserialize(str(filename))

    # Ensure the cache state remains unchanged
    assert len(cache) == 0

def test_deserialize_data_type_mismatch(tmp_path):
    """Test handling where the data structure might not be what the cache expects (e.g., a list instead of a dict)."""
    # 1. Setup: Serialize a list, but the cache might expect a dict.
    # The deserialization process itself shouldn't fail, but subsequent operations
    # might fail. We verify the deserialization succeeded and loaded the data.
    expected_data = [1, 2, 3]
    filename = create_mock_file(tmp_path, expected_data)

    cache = Cache()
    
    # 2. Execute
    cache.deserialize(str(filename))

    # 3. Assert that the data structure was loaded successfully
    assert cache._data_store == expected_data
    assert isinstance(cache._data_store, list)
    # We cannot assert len(cache) here as it relies on internal cache logic,
    # but we confirm the raw data store was updated.
