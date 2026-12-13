import pytest
import pickle
import os
from unittest.mock import patch, mock_open
from yamicache.yamicache import Cache


@pytest.fixture
def cache_instance():
    """Fixture to provide a fresh Cache instance for testing."""
    return Cache()


def test_deserialize_success(cache_instance):
    """
    Test that Cache.deserialize successfully loads data from a file and updates _data_store.
    """
    test_data = {"key1": "value1", "key2": 123}
    
    # We need to simulate the binary file content that pickle.load would read.
    # We pickle the test_data object first.
    serialized_data = pickle.dumps(test_data)

    # Use mock_open to simulate file reading
    m_open = mock_open(readdata=serialized_data)
    
    # Patch open() to return our mocked file handle
    with patch("builtins.open", m_open):
        filename = "test.cache"
        
        # Execute the method under test
        cache_instance.deserialize(filename)
        
        # Assertions
        assert cache_instance._data_store == test_data
        # Check that the file was opened in binary read mode ('rb')
        m_open.assert_called_with(filename, "rb")


def test_deserialize_file_not_found(cache_instance):
    """
    Test that Cache.deserialize raises FileNotFoundError if the file does not exist.
    """
    non_existent_file = "nonexistent.cache"

    # Since we are not using mock_open (which handles the content), 
    # we rely on the real 'open' failing.
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize(non_existent_file)


def test_deserialize_pickle_load_error(cache_instance):
    """
    Test that Cache.deserialize handles errors during pickle loading (e.g., corrupted file).
    """
    # Corrupt data: this is not a valid pickle stream
    corrupt_data = b"this is not a valid pickle"

    m_open = mock_open(readdata=corrupt_data)

    # Use patch to ensure that when pickle.load is called, it fails.
    with patch("builtins.open", m_open):
        # We expect EOFError or similar serialization error from pickle.load
        with pytest.raises(EOFError):
            cache_instance.deserialize("corrupt.cache")


def test_deserialize_empty_file(cache_instance):
    """
    Test behavior when the file exists but is empty.
    """
    # An empty file will cause pickle.load to raise EOFError
    m_open = mock_open(readdata=b"")

    with patch("builtins.open", m_open):
        # The standard behavior for pickle.load on an empty stream is EOFError
        with pytest.raises(EOFError):
            cache_instance.deserialize("empty.cache")
