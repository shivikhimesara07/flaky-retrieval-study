from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache
from pickle import UnpicklingError

@pytest.fixture
def cache_instance():
    """Fixture to provide a fresh Cache instance for testing."""
    return Cache()

def create_mock_cache_file(filepath, data):
    """Helper function to serialize data into a file."""
    with open(filepath, "wb") as f:
        pickle.dump(data, f)

def test_deserialize_success(cache_instance):
    """Test successful deserialization of a standard cache."""
    expected_data = {"key1": "value1", "key2": 123}
    
    # Setup: Create a mock serialized file
    with tempfile.NamedTemporaryFile(mode="wb", delete=False) as tmpfile:
        filepath = tmpfile.name
        create_mock_cache_file(filepath, expected_data)

    # Action: Deserialize
    cache_instance.deserialize(filepath)

    # Assertions
    assert cache_instance._data_store == expected_data
    assert len(cache_instance) == len(expected_data)

    # Cleanup
    os.unlink(filepath)

def test_deserialize_empty_cache(cache_instance):
    """Test deserialization of an empty cache file (empty dictionary)."""
    expected_data = {}
    
    # Setup: Create a mock serialized file containing an empty dict
    with tempfile.NamedTemporaryFile(mode="wb", delete=False) as tmpfile:
        filepath = tmpfile.name
        create_mock_cache_file(filepath, expected_data)

    # Action: Deserialize
    cache_instance.deserialize(filepath)

    # Assertions
    assert cache_instance._data_store == expected_data
    assert len(cache_instance) == 0

    # Cleanup
    os.unlink(filepath)

def test_deserialize_file_not_found(cache_instance):
    """Test behavior when the specified file does not exist."""
    non_existent_path = "/path/to/nonexistent/cache.dat"
    
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize(non_existent_path)

def test_deserialize_corrupted_pickle_data(cache_instance):
    """Test behavior when the file content is not valid pickle data."""
    # Setup: Create a file with arbitrary, non-pickled data
    with tempfile.NamedTemporaryFile(mode="wb", delete=False) as tmpfile:
        filepath = tmpfile.name
        tmpfile.write(b"This is not a pickle file")

    # Action & Assertions: Deserialization should fail with an UnpicklingError
    with pytest.raises((UnpicklingError, EOFError)):
        cache_instance.deserialize(filepath)

    # Cleanup
    os.unlink(filepath)
