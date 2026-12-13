from __future__ import print_function
import os
import sys
import tempfile
import pytest
import pickle
from yamicache.yamicache import Cache

@pytest.fixture
def setup_cache():
    """Fixture to provide a fresh Cache instance."""
    return Cache()

@pytest.fixture
def create_serialized_file(setup_cache):
    """
    Fixture that serializes a known state of the cache to a temporary file.
    Returns the filepath.
    """
    # Manually set up a state for serialization testing
    setup_cache._data_store = {"key1": "value1", "key2": 42}
    
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    # Simulate serialization process (we need to write the data)
    with open(filepath, "wb") as fh:
        pickle.dump(setup_cache._data_store, fh)
        
    return filepath

def test_deserialize_successful_load(setup_cache, create_serialized_file):
    """Tests that deserialize successfully loads data into the cache."""
    
    # 1. Setup: Start with an empty cache
    assert len(setup_cache) == 0
    
    # 2. Action: Deserialize the file
    filepath = create_serialized_file
    setup_cache.deserialize(filepath)
    
    # 3. Assert: Check if the state matches the serialized data
    assert len(setup_cache) > 0
    assert setup_cache._data_store == {"key1": "value1", "key2": 42}

    # Cleanup
    os.unlink(filepath)


def test_deserialize_empty_file_or_clean_load(setup_cache):
    """
    Tests deserializing a file that contains valid but empty data.
    (Though typically a cache is not saved empty, this checks the mechanics).
    """
    empty_data = {}
    
    temp_handle, filepath = tempfile.mkstemp()
    os.close(temp_handle)
    
    # Write an empty dictionary
    with open(filepath, "wb") as fh:
        pickle.dump(empty_data, fh)
        
    # Action
    setup_cache.deserialize(filepath)
    
    # Assert
    assert len(setup_cache) == 0
    assert setup_cache._data_store == {}

    # Cleanup
    os.unlink(filepath)


def test_deserialize_file_not_found(setup_cache):
    """Tests behavior when the file specified does not exist."""
    non_existent_path = "/tmp/definitely_does_not_exist_xyz123.cache"
    
    # We expect an IOError (specifically FileNotFoundError in modern Python)
    with pytest.raises(FileNotFoundError):
        setup_cache.deserialize(non_existent_path)
    
    # Ensure the cache state remains unchanged (or empty)
    assert len(setup_cache) == 0


def test_deserialize_corrupted_file(setup_cache):
    """
    Tests behavior when the file exists but contains corrupted (non-pickle) data.
    """
    filepath = None
    try:
        # Create a file containing random non-pickle data
        temp_handle, filepath = tempfile.mkstemp()
        os.close(temp_handle)
        
        # Write some garbage bytes
        with open(filepath, "wb") as fh:
            fh.write(b"This is not a valid pickle file.")
            
        # We expect EOFError or similar pickle-related exceptions
        with pytest.raises((EOFError, pickle.UnpicklingError)):
            setup_cache.deserialize(filepath)
            
    finally:
        if filepath and os.path.exists(filepath):
            os.unlink(filepath)

# Note: The existing test in the prompt handles the full serialization/deserialization cycle,
# so we focus here on the atomic behavior of the deserialize method itself.
