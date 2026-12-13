from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

# Fixture to create a populated cache instance for testing
@pytest.fixture
def populated_cache():
    c = Cache()
    # Manually populate the internal data store to ensure it's non-empty
    c._data_store['key1'] = 123
    c._data_store['list_data'] = [1, 2, 3]
    c._data_store['nested'] = {'a': 1, 'b': 2}
    return c

def test_serialize_empty_cache():
    """Test that serialization works correctly for an empty cache."""
    c = Cache()
    
    # Use tempfile for safe file creation
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)

    # 1. Serialize
    c.serialize(filepath)

    # 2. Check file existence and size (it should not be empty)
    assert os.path.exists(filepath)
    file_size = os.path.getsize(filepath)
    # Since pickle dumps a dictionary, it should have some content, even if empty.
    assert file_size > 0 

    # 3. Verify the content by deserializing into a new object
    c_new = Cache()
    with open(filepath, "rb") as fh:
        c_new._data_store = pickle.load(fh)
    
    # Assert that the new object's state matches the original empty state
    assert c_new._data_store == {}

    # Cleanup
    os.unlink(filepath)

def test_serialize_populated_cache_and_restore():
    """Test the full cycle: serialize a populated cache, clear the original, and verify restoration."""
    
    # Setup
    c_original = Cache()
    c_original._data_store = {
        'data_a': 1,
        'data_b': [42, 43],
        'data_c': {'deep': True}
    }

    # Create a temporary file
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)

    # 1. Serialize
    c_original.serialize(filepath)

    # Sanity check: ensure the file was actually written
    assert os.path.exists(filepath)
    
    # 2. Clear the original object's state
    c_original.clear()
    assert len(c_original) == 0
    assert c_original._data_store == {}

    # 3. Deserialize into a new object
    c_restored = Cache()
    with open(filepath, "rb") as fh:
        c_restored._data_store = pickle.load(fh)

    # 4. Assert the restored object matches the original state
    assert len(c_restored) > 0
    assert c_restored._data_store == c_original._data_store

    # Cleanup
    os.unlink(filepath)

def test_serialize_large_data():
    """Test serialization performance and integrity with a large dataset."""
    c = Cache()
    large_list = list(range(10000))
    c._data_store['large_list'] = large_list
    c._data_store['metadata'] = "some_string"

    # Create temporary file
    temp_handle, filepath = tempfile.mkstemp(suffix=".cache")
    os.close(temp_handle)

    # 1. Serialize
    c.serialize(filepath)

    # 2. Check file size (should be significant)
    file_size = os.path.getsize(filepath)
    assert file_size > 1000 # Ensure the file is not minimal

    # 3. Verify content integrity by loading
    c_restored = Cache()
    with open(filepath, "rb") as fh:
        data = pickle.load(fh)
    
    # Check if the large list was restored correctly
    assert len(data['large_list']) == 10000
    assert data['large_list'][9999] == 9999
    assert data['metadata'] == "some_string"

    # Cleanup
    os.unlink(filepath)

def test_serialization_file_not_found_behavior():
    """Test that serialize does not raise an error if the file handle is closed 
    or inaccessible (though standard Python file handling should prevent this)."""
    c = Cache()
    
    # Use a path that likely doesn't exist or is inaccessible
    non_existent_path = "/dev/null/unwritable_cache_file.cache" 

    # We expect the function to complete the 'with open' block, so we test the behavior
    # when the OS might prevent the write.
    
    # Note: If the OS raises a PermissionError during open, the test should ideally handle that.
    # Since we are testing the method as implemented, we test a scenario where the file path
    # is simply invalid or non-existent (which is standard behavior for 'open').
    
    # We will test a path that is *just* unlikely to be writable, but the core functionality
    # is contained within the 'with open' block, so we confirm the method runs without crashing.
    
    try:
        c.serialize(non_existent_path)
    except IOError:
        # This is the expected behavior if the file system denies write access.
        pass
    except Exception as e:
        # Catch unexpected exceptions
        pytest.fail(f"Serialization failed with an unexpected exception: {e}")

# Note: Cleanup of the temp file is handled within each test function.
