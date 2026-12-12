import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def cache_obj():
    # Initialize a cache instance for testing
    c = Cache(prefix="test_prefix", hashing=False, debug=False)
    
    # Populate the internal data store for a robust test
    c._data_store = {
        "key1": 123,
        "key2": "hello",
        "key3": [1, 2, 3],
        "key4": {"a": 1, "b": 2}
    }
    return c

def test_serialize_basic_functionality(cache_obj):
    """
    Tests that the cache data is correctly written to the specified file using pickle.
    """
    # 1. Setup temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 2. Serialize the cache
    cache_obj.serialize(filepath)

    # 3. Verification: Read the file back using pickle
    with open(filepath, "rb") as fh:
        loaded_data = pickle.load(fh)

    # 4. Assert data integrity
    assert loaded_data == cache_obj._data_store
    assert isinstance(loaded_data, dict)

    # 5. Cleanup
    os.unlink(filepath)

def test_serialize_empty_cache(cache_obj):
    """
    Tests serialization when the cache data store is empty.
    """
    # Ensure the cache is empty
    cache_obj._data_store = {}
    
    # 1. Setup temporary file
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)

    # 2. Serialize the empty cache
    cache_obj.serialize(filepath)

    # 3. Verification: Read the file back
    with open(filepath, "rb") as fh:
        loaded_data = pickle.load(fh)

    # 4. Assert the loaded data is empty
    assert loaded_data == {}

    # 5. Cleanup
    os.unlink(filepath)

def test_serialize_non_existent_path_or_permissions(cache_obj):
    """
    Tests that serialization raises an appropriate IOError if the path is invalid 
    or permissions are missing (simulating file system errors).
    
    We attempt to write to a location where we cannot write (e.g., root directory 
    on Linux/macOS without permissions).
    """
    # Use a path that is likely inaccessible or invalid
    # Note: This test might be skipped or fail depending on the environment, 
    # but it tests the expected failure mode of standard file I/O.
    
    # Attempting to write to a path that doesn't exist or is read-only.
    # For robustness, we use a path that is guaranteed to fail if run as a standard user
    # (e.g., attempting to write directly to the root directory on Unix-like systems).
    if os.name == 'posix':
        invalid_filepath = "/non_existent_dir_for_testing/cache.pkl"
        # We mock the file open or rely on the IOError/OSError being raised
        with pytest.raises((IOError, OSError)):
            cache_obj.serialize(invalid_filepath)
    else:
        # On Windows, this is harder to guarantee, so we skip or test a known failure mode.
        pass
