import collections.abc
import pickle
import os
import pytest
from unittest.mock import patch, mock_open
from yamicache.yamicache import Cache

# Define a simple object to use as test data
TEST_DATA = {"key1": "value1", "key2": 123}

@pytest.fixture
def cache_instance():
    """Fixture to provide a clean Cache instance."""
    # Ensure the cache is initialized in a standard state
    return Cache()

def test_deserialize_successful_load(cache_instance, tmp_path):
    """
    Test that deserialize successfully loads data from a valid file.
    """
    # 1. Serialize the expected data
    serialized_data = pickle.dumps(TEST_DATA)
    
    # 2. Create a temporary file and write the serialized data
    filename = tmp_path / "test_cache.dat"
    with open(filename, "wb") as f:
        f.write(serialized_data)

    # 3. Execute the function
    cache_instance.deserialize(str(filename))

    # 4. Assertions
    assert cache_instance._data_store == TEST_DATA
    # Check that the cache structure was updated
    assert cache_instance.keys() == TEST_DATA.keys()


def test_deserialize_file_not_found(cache_instance):
    """
    Test that FileNotFoundError is raised if the specified file does not exist.
    """
    non_existent_file = "non_existent_cache_file.dat"
    
    # We expect the standard open() call to fail
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize(non_existent_file)
    
    # Ensure the cache state remains unchanged
    assert cache_instance._data_store == {}


def test_deserialize_invalid_pickle_data(cache_instance, tmp_path):
    """
    Test that UnpicklingError is raised if the file contains corrupt or invalid pickle data.
    """
    # 1. Create a temporary file with garbage data (not valid pickle)
    filename = tmp_path / "corrupt_cache.dat"
    with open(filename, "wb") as f:
        f.write(b"THIS IS NOT PICKLE")

    # 2. Execute the function and expect pickle.UnpicklingError
    # Note: While sometimes this is just EOFError, pickle.load often raises UnpicklingError
    # or EOFError depending on the corruption. We catch the base pickle error for robustness.
    with pytest.raises(Exception, match="unpickling"):
        cache_instance.deserialize(str(filename))
    
    # Ensure the cache state is not modified by the failed load
    assert cache_instance._data_store == {}

# --- Alternative approach using mocking for controlled I/O ---

@patch("builtins.open")
@patch("pickle.load")
def test_deserialize_mocked_success(mock_pickle_load, mock_open, cache_instance):
    """
    Test deserialization using mocks to control file reading behavior.
    """
    expected_data = {"mock": "data"}
    
    # Configure mock_pickle_load to return the specific data
    mock_pickle_load.return_value = expected_data

    # Mock the file handle object
    mock_file_handle = mock_open(read_data=b"some binary data").return_value

    # Execute
    cache_instance.deserialize("fake_file.dat")

    # Assertions
    assert cache_instance._data_store == expected_data
    
    # Verify that the file was opened correctly (in binary read mode)
    mock_open.assert_called_with("fake_file.dat", "rb")
    # Verify that pickle.load was called with the file handle
    mock_pickle_load.assert_called_once()

@patch("builtins.open", side_effect=FileNotFoundError)
def test_deserialize_mocked_file_not_found_2(mock_open, cache_instance):
    """
    Test FileNotFoundError using mocks.
    """
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize("definitely_not_here.dat")
