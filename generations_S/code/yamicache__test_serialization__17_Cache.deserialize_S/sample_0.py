import pytest
import pickle
import os
from yamicache.yamicache import Cache

def test_deserialize_success(tmp_path):
    """
    Test successful deserialization of a valid pickle file.
    """
    c = Cache()
    
    # Data we want to serialize
    data = {
        "key1": "value1",
        "key2": 12345,
        "list_key": [1, 2, 3]
    }

    # 1. Serialize the data to a temporary file
    filename = tmp_path / "test_cache.dat"
    with open(filename, "wb") as fh:
        pickle.dump(data, fh)

    # 2. Clear the cache state (though it should be empty initially)
    c._data_store = {}
    
    # 3. Deserialize
    c.deserialize(filename)

    # 4. Assertions
    assert c._data_store == data
    assert len(c) == 3

def test_deserialize_empty_data(tmp_path):
    """
    Test deserialization when the file contains valid but empty pickle data (e.g., an empty dict).
    """
    c = Cache()
    
    # 1. Serialize an empty dictionary
    filename = tmp_path / "empty_cache.dat"
    empty_data = {}
    with open(filename, "wb") as fh:
        pickle.dump(empty_data, fh)

    # 2. Deserialize
    c.deserialize(filename)

    # 3. Assertions
    assert c._data_store == {}
    assert len(c) == 0

def test_deserialize_file_not_found(tmp_path):
    """
    Test that FileNotFoundError is raised if the file does not exist.
    """
    c = Cache()
    non_existent_file = tmp_path / "missing.dat"

    # We expect the function to raise an OSError (specifically FileNotFoundError)
    with pytest.raises(FileNotFoundError):
        c.deserialize(non_existent_file)

def test_deserialize_corrupted_data(tmp_path):
    """
    Test that pickle.UnpicklingError (or EOFError) is raised if the file content is corrupt.
    """
    c = Cache()
    filename = tmp_path / "corrupt.dat"
    
    # Write non-pickle data (e.g., just random bytes)
    with open(filename, "wb") as fh:
        fh.write(b'This is not a pickle')

    # We expect pickle.UnpicklingError
    with pytest.raises(pickle.UnpicklingError):
        c.deserialize(filename)

def test_deserialize_empty_file(tmp_path):
    """
    Test deserialization when the file exists but is completely empty.
    pickle.load on an empty file typically raises EOFError.
    """
    c = Cache()
    filename = tmp_path / "empty_file.dat"
    
    # Create an empty file
    open(filename, "wb").close()

    # We expect EOFError
    with pytest.raises(EOFError):
        c.deserialize(filename)
