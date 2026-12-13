import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

# Fixture to provide a fresh Cache instance for testing
@pytest.fixture
def cache_instance():
    # We initialize a cache with minimal settings for the test
    return Cache()

def test_deserialize_successful_restoration(cache_instance):
    """
    Tests that deserialize correctly loads data and restores the cache state.
    """
    # 1. Setup: Create data and serialize it
    original_data = {"key1": "value1", "count": 100, "list": [1, 2]}
    
    # Manually set the internal state of the cache to the original data
    cache_instance._data_store = original_data
    
    # Use a temporary file to simulate serialization
    with tempfile.mkstemp(suffix=".cache") as tmpfile:
        fd, filepath = tmpfile
        
        # Serialize the data using pickle (mimicking the state before clearing)
        with open(filepath, "wb") as f:
            pickle.dump(original_data, f)

    # 2. Test Prep: Clear the cache to ensure a fresh start
    cache_instance._data_store = {}
    assert len(cache_instance) == 0

    # 3. Execution: Deserialize the file
    cache_instance.deserialize(filepath)

    # 4. Assertions
    assert len(cache_instance) > 0
    assert cache_instance._data_store == original_data
    assert cache_instance["key1"] == "value1"

    # Cleanup
    os.unlink(filepath)

def test_deserialize_file_not_found(cache_instance):
    """
    Tests that FileNotFoundError is raised if the specified file does not exist.
    """
    non_existent_path = "/this/path/does/not/exist/file.cache"
    
    # Assert that the expected exception occurs
    with pytest.raises(FileNotFoundError):
        cache_instance.deserialize(non_existent_path)

def test_deserialize_corrupted_file(cache_instance):
    """
    Tests that an error (related to pickle/EOF) is raised if the file 
    exists but contains invalid data.
    """
    # Create a temporary file with garbage data
    with tempfile.mkstemp(suffix=".cache") as tmpfile:
        fd, filepath = tmpfile
        
        # Write non-pickle data (e.g., plain text)
        with open(filepath, "wb") as f:
            f.write(b"This is not pickled data.")

        # Execute and assert the expected exception (pickle.UnpicklingError or EOFError depending on Python version/data)
        # We specifically catch the standard exceptions related to reading binary data
        with pytest.raises((EOFError, pickle.UnpicklingError)):
            cache_instance.deserialize(filepath)

        # Cleanup
        os.unlink(filepath)
