from __future__ import print_function
import os
import tempfile
import pickle
import pytest
from yamicache.yamicache import Cache

@pytest.fixture
def populated_cache():
    """Fixture providing a Cache instance with data."""
    c = Cache()
    test_data = {
        "key1": [1, 2, 3],
        "key2": "test string",
        "key3": {"nested": True}
    }
    # Manually populate the internal store since we are testing serialization,
    # not the caching mechanism itself.
    c._data_store = test_data
    return c

def test_serialize_data_integrity(populated_cache):
    """Test that the data is correctly serialized and matches the original state."""
    original_data = populated_cache._data_store.copy()

    # Create a temporary file path
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        filepath = tmp.name

    try:
        # Action: Serialize the cache
        populated_cache.serialize(filepath)

        # Validation 1: Check if the file exists and has content
        assert os.path.exists(filepath)
        assert os.path.getsize(filepath) > 0

        # Validation 2: Deserialize (read back) the data to ensure integrity
        with open(filepath, "rb") as fh:
            loaded_data = pickle.load(fh)

        # Validation 3: Compare loaded data to original data
        assert loaded_data == original_data

    finally:
        # Cleanup
        os.unlink(filepath)

def test_serialize_empty_cache():
    """Test serialization when the cache store is empty."""
    c = Cache()
    original_data = {}

    # Create a temporary file path
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        filepath = tmp.name

    try:
        # Action: Serialize the empty cache
        c.serialize(filepath)

        # Validation 1: Check if the file exists
        assert os.path.exists(filepath)

        # Validation 2: Deserialize and check content
        with open(filepath, "rb") as fh:
            loaded_data = pickle.load(fh)
        
        assert loaded_data == original_data

    finally:
        # Cleanup
        os.unlink(filepath)

def test_serialize_file_not_writable():
    """Test serialization failure when the target file path is protected/invalid."""
    c = Cache()
    c._data_store = {"test": 1}

    # Attempt to write to a path that is unlikely to be writable (e.g., root directory on Linux/macOS, or a restricted system folder)
    # Note: This test may behave differently based on OS permissions.
    if os.name != 'nt': # Skip Windows specific permission checks for simplicity, focus on common failure modes
        protected_filepath = "/root/unwritable_cache.pkl"

        # We expect an IOError/PermissionError
        with pytest.raises((IOError, PermissionError)):
            c.serialize(protected_filepath)
    else:
        # Windows specific cleanup/path handling might be required for this test to be truly robust
        pass
