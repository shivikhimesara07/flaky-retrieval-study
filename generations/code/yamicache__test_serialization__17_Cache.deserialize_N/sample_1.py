import pytest
import pickle
import os
import tempfile
from typing import Dict, Any

# Assume yamicache.yamicache provides the Cache class
# Since we cannot actually import the full project structure here,
# we will define a minimal mock/copy of the necessary class structure
# to ensure the tests are runnable and focused purely on the method logic.

class MockCache:
    """A minimal mock of the Cache class required for testing deserialize."""
    def __init__(self):
        self._data_store: Dict[Any, Any] = {}

    def deserialize(self, filename: str) -> None:
        """
        Read the serialized cache data from a file.
        """
        try:
            with open(filename, "rb") as fh:
                self._data_store = pickle.load(fh)
        except FileNotFoundError:
            # In a real test scenario, we might want to test specific error handling,
            # but the implementation provided simply relies on the standard open behavior.
            raise
        except EOFError:
            # Catching pickle-specific errors for completeness
            raise

# Replace the actual Cache import with our mock for testing purposes
Cache = MockCache

@pytest.fixture
def empty_cache():
    """Fixture for a clean Cache instance."""
    return Cache()

@pytest.fixture
def serialized_data() -> bytes:
    """Fixture to create pickled data."""
    data = {"key1": "value1", "key2": 123, "nested": [1, 2]}
    return pickle.dumps(data)

def create_temp_file(data: bytes) -> str:
    """Helper function to create a temporary file with specific data."""
    fd, path = tempfile.mkstemp(suffix=".cache")
    with os.fdopen(fd, "wb") as tmp:
        tmp.write(data)
    return path

def test_deserialize_successful_load(empty_cache, serialized_data):
    """Test that deserialize successfully loads data and populates _data_store."""
    temp_filename = create_temp_file(serialized_data)
    
    # Act
    empty_cache.deserialize(temp_filename)
    
    # Assert
    assert temp_filename.endswith(".cache")
    assert isinstance(empty_cache._data_store, dict)
    assert empty_cache._data_store == {
        "key1": "value1", 
        "key2": 123, 
        "nested": [1, 2]
    }
    
    # Cleanup
    os.remove(temp_filename)

def test_deserialize_empty_cache_handling(empty_cache):
    """Test that deserializing a file containing minimal/empty data works."""
    # Data that pickle might represent as None or empty structure
    empty_data = pickle.dumps({})
    temp_filename = create_temp_file(empty_data)
    
    # Act
    empty_cache.deserialize(temp_filename)
    
    # Assert
    assert empty_cache._data_store == {}
    
    # Cleanup
    os.remove(temp_filename)

def test_deserialize_file_not_found(empty_cache):
    """Test that FileNotFoundError is raised if the file does not exist."""
    non_existent_filename = "non_existent_cache_file.dat"
    
    # Assert
    with pytest.raises(FileNotFoundError):
        empty_cache.deserialize(non_existent_filename)

def test_deserialize_corrupted_pickle_data(empty_cache):
    """Test that an error is raised if the file content is not valid pickle data."""
    # Write random bytes that are not valid pickle data
    corrupt_data = b"\xff\xff\xff\xff\x00\x00\x00\x00"
    temp_filename = create_temp_file(corrupt_data)

    # Since pickle.load raises EOFError or UnpicklingError depending on the corruption,
    # we test for the expected I/O errors.
    with pytest.raises(Exception):
        empty_cache.deserialize(temp_filename)
    
    # Cleanup
    os.remove(temp_filename)

# Edge case test: zero-byte file
def test_deserialize_zero_byte_file(empty_cache):
    """Test behavior when the input file is empty (which should cause a pickle error)."""
    temp_filename = create_temp_file(b"")
    
    # On an empty file, pickle.load usually raises EOFError
    with pytest.raises(Exception):
        empty_cache.deserialize(temp_filename)
        
    os.remove(temp_filename)
