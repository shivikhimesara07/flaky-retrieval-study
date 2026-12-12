import pickle
import os
import pytest
from yamicache.yamicache import Cache

# Since we are testing Cache.serialize, we need a way to ensure the
# Cache object has data to serialize. We will manually manipulate _data_store
# in the tests, as setting up a full decorator system is overkill.

def test_serialize_empty_cache(tmp_path):
    """Test serializing an empty cache successfully."""
    cache = Cache()
    filename = tmp_path / "empty_cache.pkl"

    # Act
    cache.serialize(str(filename))

    # Assert the file exists
    assert os.path.exists(filename)

    # Verification: Read the file back and ensure _data_store is empty
    with open(filename, "rb") as fh:
        restored_data = pickle.load(fh)

    assert restored_data == {}

def test_serialize_populated_cache(tmp_path):
    """Test serializing a cache containing simple data successfully."""
    cache = Cache()
    # Manually populate the internal data store
    cache._data_store = {
        "key1": 123,
        "key2": "some string",
        "key3": [1, 2, 3]
    }
    filename = tmp_path / "populated_cache.pkl"

    # Act
    cache.serialize(str(filename))

    # Assert the file exists
    assert os.path.exists(filename)

    # Verification: Read the file back and ensure data integrity
    with open(filename, "rb") as fh:
        restored_data = pickle.load(fh)

    assert restored_data == cache._data_store

def test_serialize_complex_data_types(tmp_path):
    """Test serialization of complex (but picklable) objects."""
    cache = Cache()
    
    # Create a complex object that is still picklable
    class TestObject:
        def __init__(self, value):
            self.value = value

    cache._data_store = {
        "object_key": TestObject(42),
        "nested_dict": {"a": 1, "b": None},
        "set_key": {1, 2, 3}
    }
    filename = tmp_path / "complex_data_cache.pkl"

    # Act
    cache.serialize(str(filename))

    # Verification: Read the file back and check the structure
    with open(filename, "rb") as fh:
        restored_data = pickle.load(fh)

    assert restored_data["object_key"].value == 42
    assert restored_data["nested_dict"]["a"] == 1
    assert restored_data["set_key"] == {1, 2, 3}

def test_serialize_file_not_found_or_permission_error(tmp_path):
    """Test robustness when the file cannot be written (e.g., parent directory missing)."""
    cache = Cache()
    # Use a filename structure that is highly unlikely to exist or be writable
    # outside of the standard temporary directory structure.
    # We use a path segment that is usually restricted or doesn't exist.
    unwritable_filename = tmp_path / "non_existent_dir/file.pkl"
    
    # Ensure the parent directory doesn't exist
    if unwritable_filename.parent.exists():
        # Clean up if setup somehow created it
        import shutil
        shutil.rmtree(unwritable_filename.parent)

    # Check if serialization fails as expected (IOError or similar)
    with pytest.raises(IOError):
        cache.serialize(str(unwritable_filename))

def test_serialize_non_writable_path(tmp_path):
    """Test when the target path exists but is read-only (simulated)."""
    cache = Cache()
    # Create a file and then attempt to open it in 'wb' mode, which usually fails
    # if the OS restricts writes, but standard Python behavior might just truncate.
    # To reliably simulate a permission error, we simulate a file that is read-only.
    
    read_only_filename = tmp_path / "read_only.pkl"
    
    # Create the file initially
    with open(read_only_filename, "w") as f:
        f.write("initial data")
    
    # Set the file permissions to read-only (0o444)
    # Note: This modification is OS-dependent, but it's the best simulation.
    # We use os.chmod which should raise an OSError/IOError on Linux/macOS.
    try:
        os.chmod(read_only_filename, 0o444)
    except OSError:
        # Skip test if OS doesn't support chmod easily (e.g., some Windows mounts)
        pytest.skip("Skipping permission test: OS does not support reliable chmod for testing.")

    # Act and Assert: Serialization should fail
    with pytest.raises((IOError, OSError)):
        cache.serialize(str(read_only_filename))
    
    # Cleanup the read-only file state
    try:
        os.chmod(read_only_filename, 0o666)
    except Exception:
        pass # Ignore cleanup errors
