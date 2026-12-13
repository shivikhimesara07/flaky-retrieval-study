import pytest
import pickle
import os
from unittest.mock import patch, MagicMock
from yamicache.yamicache import Cache
import collections.abc # Although Cache uses it, we need it for typing/context if we were testing the base class directly

# Helper function to create a dummy cache instance
@pytest.fixture
def cache():
    """Fixture for a basic Cache instance."""
    return Cache()

# Helper function to read data back from a file
def deserialize(filename):
    """Reads and deserializes the data from a file."""
    try:
        with open(filename, "rb") as fh:
            return pickle.load(fh)
    except FileNotFoundError:
        return None
    except Exception as e:
        pytest.fail(f"Deserialization failed: {e}")

def test_serialize_basic_successful(cache):
    """Tests that the cache is successfully serialized to a file."""
    filename = "test_cache_basic.dat"

    # 1. Serialize
    cache.serialize(filename)

    # 2. Check if the file exists
    assert os.path.exists(filename)

    # 3. Check data integrity (the serialized data should match the internal state)
    data_after_serialization = deserialize(filename)
    
    # Since Cache holds data in self._data_store, we check that structure
    assert data_after_serialization == cache._data_store

    # 4. Cleanup
    os.remove(filename)

def test_serialize_with_data(cache):
    """Tests serialization when the cache contains data."""
    # Populate the cache
    cache._data_store['key1'] = 'value1'
    cache._data_store[123] = [1, 2, 3]
    
    filename = "test_cache_with_data.dat"

    # 1. Serialize
    cache.serialize(filename)

    # 2. Check file existence
    assert os.path.exists(filename)

    # 3. Check data integrity
    data_after_serialization = deserialize(filename)
    
    # Ensure the structure and content are preserved
    assert data_after_serialization == cache._data_store
    assert len(data_after_serialization) == 2

    # 4. Cleanup
    os.remove(filename)

def test_serialize_empty_cache(cache):
    """Tests serialization when the cache is empty."""
    # Cache is already empty by default
    filename = "test_cache_empty.dat"

    # 1. Serialize
    cache.serialize(filename)

    # 2. Check file existence
    assert os.path.exists(filename)

    # 3. Check data integrity
    data_after_serialization = deserialize(filename)
    
    # The stored dictionary should be empty
    assert data_after_serialization == {}
    assert len(data_after_serialization) == 0

    # 4. Cleanup
    os.remove(filename)

@patch('builtins.open')
def test_serialize_file_write_error(mock_open, cache):
    """
    Tests behavior when the underlying file writing mechanism fails (e.g., permission denied).
    Since the method uses a context manager, we simulate an IOError during the dump process.
    """
    filename = "test_cache_error.dat"
    
    # Set up the mock file handler to raise an IOError when 'wb' mode is entered
    mock_file = MagicMock()
    mock_file.write.side_effect = IOError("Permission denied")
    mock_open.return_value = mock_file

    # We expect the exception to propagate out of the context manager
    with pytest.raises(IOError, match="Permission denied"):
        cache.serialize(filename)

    # Ensure the file was never successfully created
    assert not os.path.exists(filename)

def test_serialize_non_picklable_data_raises_error(cache):
    """
    Tests that if data is not picklable, the process fails (as warned in docstring).
    We simulate this by manually placing an unpicklable object in the cache.
    """
    # A common non-picklable object is a file descriptor or an actively managed resource.
    # We use a custom class that intentionally lacks __getstate__
    class UnpicklableObject:
        def __init__(self):
            pass
    
    unpicklable_instance = UnpicklableObject()
    cache._data_store['problem_key'] = unpicklable_instance
    
    filename = "test_cache_unpicklable.dat"

    # We expect pickle.dump to raise a PicklingError
    with pytest.raises(pickle.PicklingError):
        cache.serialize(filename)

    # Cleanup (if the file was partially created and exists)
    if os.path.exists(filename):
        os.remove(filename)
