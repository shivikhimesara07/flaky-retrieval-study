import pickle
import os
import pytest
from yamicache.yamicache import Cache

def create_mock_cache(data_store):
    """Helper function to create a Cache instance with a specific state."""
    c = Cache()
    c._data_store = data_store
    return c

def test_deserialize_success_standard(tmp_path):
    """Test successful deserialization of standard dictionary data."""
    # 1. Setup the data
    expected_data = {"key1": "value1", "key2": 42}
    
    # 2. Create a temporary file and dump the data
    file_path = tmp_path / "test_data.cache"
    with open(file_path, "wb") as f:
        pickle.dump(expected_data, f)

    # 3. Initialize the cache and deserialize
    c = Cache()
    c.deserialize(str(file_path))

    # 4. Assertions
    assert c._data_store == expected_data
    assert len(c) == 2

def test_deserialize_success_empty_data(tmp_path):
    """Test successful deserialization when the cache data is empty."""
    # 1. Setup the data
    expected_data = {}
    
    # 2. Create a temporary file and dump the data
    file_path = tmp_path / "empty_data.cache"
    with open(file_path, "wb") as f:
        pickle.dump(expected_data, f)

    # 3. Initialize the cache and deserialize
    c = Cache()
    c.deserialize(str(file_path))

    # 4. Assertions
    assert c._data_store == {}
    assert len(c) == 0

def test_deserialize_file_not_found(tmp_path):
    """Test that FileNotFoundError is raised when the file does not exist."""
    non_existent_path = tmp_path / "missing_file.cache"

    c = Cache()
    
    # Expecting FileNotFoundError (which is usually an OSError wrapper around ENOENT)
    with pytest.raises(FileNotFoundError):
        c.deserialize(str(non_existent_path))

def test_deserialize_corrupted_data(tmp_path):
    """Test that a pickle error is raised when the file content is corrupted."""
    # 1. Setup a file that is not valid pickle data (e.g., plain text)
    file_path = tmp_path / "corrupted_data.cache"
    with open(file_path, "wb") as f:
        f.write(b"This is definitely not a pickle file.")

    # 2. Initialize the cache
    c = Cache()

    # 3. Expecting pickle.UnpicklingError (or related OSError/EOFError)
    # We check for the common exceptions raised during malformed unpickling.
    with pytest.raises((EOFError, pickle.UnpicklingError)):
        c.deserialize(str(file_path))

def test_deserialize_non_dict_data(tmp_path):
    """
    Test scenario where the file successfully loads data, but the root object
    is not a dict (e.g., a list).
    """
    # 1. Setup data (a list)
    expected_data = [1, 2, 3]
    
    # 2. Create a temporary file and dump the data
    file_path = tmp_path / "list_data.cache"
    with open(file_path, "wb") as f:
        pickle.dump(expected_data, f)

    # 3. Initialize the cache and deserialize
    c = Cache()
    c.deserialize(str(file_path))

    # 4. Assertions
    # The internal state is updated, even if it's not a dict, which is technically
    # what the function does. The calling code must validate the structure.
    assert c._data_store == expected_data
    assert isinstance(c._data_store, list)
    assert not hasattr(c._data_store, "keys") # Ensure it's not behaving like a dict
