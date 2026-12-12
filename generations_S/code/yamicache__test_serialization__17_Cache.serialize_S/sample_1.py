from __future__ import print_function
import pytest
import pickle
import os
from pathlib import Path
from yamicache.yamicache import Cache

def test_serialize_basic_success(tmp_path):
    """
    Tests successful serialization of a cache containing data.
    """
    # 1. Setup the cache and populate it
    cache = Cache()
    cache._data_store = {
        "key1": 123,
        "key2": [1, 2, 3],
        "key3": {"a": "b"}
    }

    # 2. Define temporary file path
    filename = tmp_path / "test_cache.dat"

    # 3. Execute the function under test
    cache.serialize(filename)

    # 4. Verification: Check the file exists and is not empty
    assert filename.exists()
    assert os.path.getsize(filename) > 0

    # 5. Verification: Read the data back to ensure integrity
    with open(filename, "rb") as fh:
        reloaded_data = pickle.load(fh)

    assert reloaded_data == cache._data_store
    assert len(reloaded_data) == 3

def test_serialize_empty_cache(tmp_path):
    """
    Tests serialization of an empty cache.
    """
    # 1. Setup the cache (empty)
    cache = Cache()
    # _data_store is initialized as {}
    
    # 2. Define temporary file path
    filename = tmp_path / "empty_cache.dat"

    # 3. Execute the function under test
    cache.serialize(filename)

    # 4. Verification: Check the file exists
    assert filename.exists()

    # 5. Verification: Read the data back
    with open(filename, "rb") as fh:
        reloaded_data = pickle.load(fh)

    assert reloaded_data == {}
    assert len(reloaded_data) == 0

def test_serialize_with_prefix(tmp_path):
    """
    Tests serialization when the cache has a prefix (though serialization
    only uses _data_store, we ensure the cache state is consistent).
    """
    cache = Cache(prefix="test_app")
    cache._data_store = {
        "test_key": 42
    }
    
    filename = tmp_path / "prefixed_cache.dat"
    
    # Execute
    cache.serialize(filename)
    
    # Verify
    assert filename.exists()
    
    # Check content
    with open(filename, "rb") as fh:
        reloaded_data = pickle.load(fh)
    
    assert reloaded_data == cache._data_store

def test_serialize_file_not_writable(tmp_path):
    """
    Tests the behavior when the file cannot be opened for writing.
    (Requires attempting to write to a path that is not a file).
    """
    cache = Cache()
    # Use a directory path instead of a file path
    unwritable_path = tmp_path / "a_directory"

    # The 'with open(filename, "wb") as fh:' block will fail if the path is a directory
    # because 'open' expects a file, not a directory handle, in this context.
    with pytest.raises(IsADirectoryError):
        # Although the specific OS exception might vary, testing for the fundamental
        # I/O failure related to trying to write a file to a directory is sufficient.
        # In this setup, Python's built-in 'open' might raise OSError or similar,
        # but since we are testing the method itself, we check for the expected failure mode.
        cache.serialize(unwritable_path)

def test_serialize_file_permissions_error(tmp_path):
    """
    Tests the behavior when the file is created but writing is immediately restricted.
    (Simulating permissions issues).
    """
    cache = Cache()
    filename = tmp_path / "restricted.dat"
    
    # 1. Create the file
    try:
        with open(filename, "w") as f:
            f.write("Test")
    except Exception:
        # Skip test if creation fails for some reason
        return

    # 2. Attempt to change permissions to read-only (on POSIX systems)
    # Note: This test relies on the OS allowing chmod, which is generally true.
    try:
        import stat
        os.chmod(filename, stat.S_IRUSR) # Only readable by owner
    except OSError:
        # If chmod fails (e.g., Windows restrictions), skip the test.
        pytest.skip("OS does not support setting file permissions for testing.")

    # 3. Attempt serialization (which requires writing 'wb')
    with pytest.raises((IOError, OSError)):
        cache.serialize(filename)
    
    # Cleanup
    os.chmod(filename, 0o666) # Reset permissions before final removal
    os.remove(filename)
