import os
import tempfile
import pickle
import numpy as np
import pytest
from abc import ABC
from unittest.mock import MagicMock, patch

# Assuming the structure allows direct import of the base class
from pyradigm.base import BaseDataset, ConstantValuesException, PyradigmException 

# --- Helper Class for Testing ---
# Since BaseDataset is an ABC, we create a concrete subclass to test its methods
class MockDataset(BaseDataset):
    """A concrete implementation of BaseDataset for testing purposes."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize necessary properties that are usually set by subclasses
        self.num_features = 3
        self.num_samplets = 2
        self._data = np.random.rand(self.num_features, self.num_samplets).astype(np.float32)
        self._targets = np.random.rand(self.num_samplets).astype(np.float32)
        self._description = "Test"
        self._feature_names = ["A", "B", "C"]
        self._attr = {}
        self._attr_dtype = None
        self._dataset_attr = None

    # Override internal checks to allow controlled testing of the save method logic
    def _check_for_constant_features_in_samplets(self, data):
        """Simulates the per-samplet check, which should raise ConstantValuesException."""
        # We assume this check is triggered by the dataset state
        if np.allclose(data[:, 0], data[:, 1]): # Simple simulated check for constant features in one samplet
             raise ConstantValuesException("Simulated constant features in samplet.")
        pass

    def _check_for_constant_features_across_samplets(self, data):
        """Simulates the per-feature check, which should raise ConstantValuesException."""
        # We assume this check is triggered by the dataset state
        if np.allclose(data[0, :], data[1, :]): # Simple simulated check for constant features across samples
             raise ConstantValuesException("Simulated constant features across samples.")
        pass

# --- Fixtures ---

@pytest.fixture
def ds():
    """Provides a standard MockDataset instance."""
    return MockDataset()

@pytest.fixture
def tmp_file_path(tmp_path):
    """Provides a temporary file path for testing."""
    return tmp_path / "test_dataset.pkl"

# --- Tests ---

def test_save_success(ds, tmp_file_path):
    """Test that the save method successfully writes the dataset to disk."""
    
    # 1. Setup: Ensure internal state is ready (MockDataset handles this)
    
    # 2. Execute
    ds.save(tmp_file_path)
    
    # 3. Assert
    assert os.path.exists(tmp_file_path)
    
    # Optional: Verify content by loading it back
    with open(tmp_file_path, 'rb') as f:
        data, targets, dtype, target_type, description, num_features, feature_names, attr, attr_dtype, dataset_attr = pickle.load(f)
    
    assert data.shape == (ds.num_features, ds.num_samplets)
    assert num_features == ds.num_features
    assert targets.shape[0] == ds.num_samplets
    assert description == ds._description


def test_save_io_error(ds, tmp_file_path):
    """Test that saving fails gracefully when an IOError occurs."""
    
    # Use a path that is likely unwritable (e.g., attempting to write to a non-existent parent directory)
    unwritable_path = tempfile.mkdtemp() + "/nonexistent_file.pkl"
    
    # Ensure the parent directory doesn't exist, forcing a path creation failure
    if os.path.exists(unwritable_path):
        os.remove(unwritable_path)
    
    # We expect the internal 'try/except' block to catch the underlying OS error 
    # and re-raise it as a custom IOError.
    with pytest.raises(IOError) as excinfo:
        ds.save(unwritable_path)
    
    assert "Unable to save the dataset to file" in str(excinfo.value)


# --- Sanity Check Failure Tests ---

def setup_dataset_for_constant_check(ds):
    """Helper to force the internal checks to fail by setting the data state."""
    
    # This setup bypasses normal data generation and uses the internal logic 
    # of the MockDataset to force a failure during the sanity check.
    
    # For the purpose of testing the logic flow of save(), we must assume 
    # the dataset state is set such that the internal checks *will* raise 
    # ConstantValuesException.
    
    # We manually set the data to meet the condition simulated in MockDataset:
    # np.allclose(data[:, 0], data[:, 1])
    ds._data = np.full((ds.num_features, ds.num_samplets), 5.0)
    
    # Reset the mock to ensure checks run
    ds.num_samplets = 2
    ds._num_features = 3

def test_save_constant_features_in_samplet_failure(ds, tmp_file_path):
    """Test failure when allowing constant features per samplet is False."""
    
    # 1. Setup: Force the internal check to fail (per-samplet)
    setup_dataset_for_constant_check(ds)
    
    # 2. Execute
    # Set the flag to False, triggering the check
    with pytest.raises(ConstantValuesException):
        ds.save(tmp_file_path, allow_constant_features=False, allow_constant_features_across_samplets=True)


def test_save_constant_features_across_samplets_failure(ds, tmp_file_path):
    """Test failure when allowing constant features across samplets is False."""

    # 1. Setup: Force the internal check to fail (per-feature across samples)
    setup_dataset_for_constant_check(ds)
    
    # 2. Execute
    # Set the flag to False, triggering the check
    with pytest.raises(ConstantValuesException):
        ds.save(tmp_file_path, allow_constant_features=True, allow_constant_features_across_samplets=False)


def test_save_constant_features_allowed_success(ds, tmp_file_path):
    """Test that saving succeeds when both constant feature checks are explicitly allowed (True)."""
    
    # 1. Setup: Force the internal checks to fail (this would normally raise an exception)
    setup_dataset_for_constant_check(ds)
    
    # 2. Execute
    # By passing True for both flags, the sanity checks are skipped, and saving should proceed.
    ds.save(tmp_file_path, allow_constant_features=True, allow_constant_features_across_samplets=True)
    
    # 3. Assert
    assert os.path.exists(tmp_file_path)
