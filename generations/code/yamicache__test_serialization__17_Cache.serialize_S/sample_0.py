import pytest
import pickle
from pathlib import Path
from yamicache.yamicache import Cache

@pytest.fixture
def populated_cache():
    """Fixture to provide a Cache instance with data."""
    c = Cache()
    # Manually populate the internal data store to simulate usage
    c._data_store = {
        "key1": 123,
        "key2": [1, 2, 3],
        "key3": {"a": "b"}
    }
    return c

@pytest.fixture
def empty_cache():
    """Fixture to provide an empty Cache instance."""
    return Cache()

def test_serialize_success_populated_cache(populated_cache, tmp_path):
    """Test that a populated cache serializes successfully and the file is created."""
    filename = tmp_path / "test_cache.pkl"
    
    # 1. Act: Serialize the cache
    populated_cache.serialize(filename)
    
    # 2. Assert: Check file existence and size (must be non-zero)
    assert filename.exists()
    assert filename.stat().st_size > 0

    # 3. Verify data integrity (read back)
    with open(filename, "rb") as fh:
        loaded_data = pickle.load(fh)
    
    assert loaded_data == populated_cache._data_store

def test_serialize_success_empty_cache(empty_cache, tmp_path):
    """Test that an empty cache serializes successfully."""
    filename = tmp_path / "empty_cache.pkl"
    
    # 1. Act: Serialize the cache
    empty_cache.serialize(filename)
    
    # 2. Assert: Check file existence
    assert filename.exists()

    # 3. Verify data integrity (read back)
    with open(filename, "rb") as fh:
        loaded_data = pickle.load(fh)
    
    assert loaded_data == {}

def test_serialize_file_integrity_with_complex_data(tmp_path):
    """Test serialization with data types that might challenge pickle."""
    
    complex_data = {
        1: "string value",
        2.5: None,
        (1, 2): True,
        "list_of_tuples": [(1, 2), (3, 4)]
    }
    
    c = Cache()
    c._data_store = complex_data
    filename = tmp_path / "complex_cache.pkl"
    
    # 1. Act: Serialize
    c.serialize(filename)
    
    # 2. Verify data integrity (read back)
    with open(filename, "rb") as fh:
        loaded_data = pickle.load(fh)
    
    assert loaded_data == complex_data

def test_serialize_file_not_found_or_unwritable(tmp_path, monkeypatch):
    """
    Test scenario where the target file cannot be opened for writing.
    We mock the built-in open function to raise an IOError.
    """
    
    c = Cache()
    
    # Mock open() to always raise an IOError when called for 'wb' mode
    def mock_open(name, mode):
        if mode == "wb":
            raise IOError("Permission denied or disk full")
        return object()

    monkeypatch.setattr("builtins.open", mock_open)
    
    filename = tmp_path / "unwritable_cache.pkl"
    
    # Assert that the method raises an IOError (or related OSError)
    with pytest.raises(IOError):
        c.serialize(filename)

def test_serialize_state_is_preserved_across_calls(populated_cache, tmp_path):
    """Ensure that the cache object itself remains consistent after serialization."""
    
    initial_data = populated_cache._data_store
    filename = tmp_path / "state_check.pkl"
    
    # 1. Act: Serialize
    populated_cache.serialize(filename)
    
    # 2. Assert: Check that the internal state of the Cache object hasn't been corrupted
    # (e.g., the internal _data_store dictionary still contains the data)
    assert populated_cache._data_store == initial_data
    
    # 3. Verify the file content (as a secondary check)
    with open(filename, "rb") as fh:
        reloaded_data = pickle.load(fh)
    assert reloaded_data == initial_data
