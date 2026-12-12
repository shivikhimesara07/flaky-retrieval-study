import pytest
import numpy as np
import os
import pickle
from unittest.mock import patch, MagicMock
from pyradigm.base import BaseDataset
from pyradigm.base import ConstantValuesException
from pyradigm.base import IOError as PyradigmIOError # Use the specific IOError from the project context
from os.path import join as pjoin
from pathlib import Path

# Define a simple concrete dataset class for testing
class TestDataset(BaseDataset):
    """A concrete implementation of BaseDataset for testing save functionality."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._data = []
        self._targets = []
        self._feature_names = []
        self._num_features = 0
        self.num_samplets = 0
        self._description = None
        self._attr = None
        self._attr_dtype = None
        self._dataset_attr = None

    def add_samplet(self, samplet_id, features, target):
        # Simplified implementation for testing
        features_array = np.asarray(features)
        self._data.append(features_array)
        self._targets.append(target)
        self.num_samplets += 1
        if self._num_features == 0:
            self._num_features = features_array.shape[1]

    def del_samplet(self, samplet_id):
        # Simplified deletion (not strictly necessary for save tests, but good practice)
        self.num_samplets -= 1

    def data_and_targets(self):
        # Returns data matrix, targets, id_list
        if not self._data:
            return np.array([]), np.array([]), []
        
        # Assuming all features have the same number of columns (features)
        data_matrix = np.stack(self._data, axis=0)
        targets = np.array(self._targets)
        id_list = [f"id_{i}" for i in range(self.num_samplets)]
        return data_matrix, targets, id_list

    # Mock/Stub internal checks needed by the save method
    # These stubs allow us to control when the exceptions are raised for testing.
    def _check_for_constant_features_in_samplets(self, data):
        # Simulate a check that raises ConstantValuesException
        # For testing purposes, we'll assume if called, it might raise.
        # The actual implementation logic is outside the scope of this test,
        # so we rely on external patching or specific test data construction.
        pass

    def _check_for_constant_features_across_samplets(self, data_matrix):
        # Simulate a check that raises ConstantValuesException
        pass


def setup_test_environment():
    """Creates a temporary directory and returns a file path."""
    temp_dir = Path("./tmp_test_ds")
    temp_dir.mkdir(exist_ok=True)
    file_path = temp_dir / "test_dataset.pkl"
    return str(file_path), temp_dir

@pytest.fixture(scope="function")
def dataset():
    """Fixture providing a fresh test dataset instance."""
    ds = TestDataset(target_type=float, dtype=np.float64)
    return ds

@pytest.fixture(scope="function")
def file_path():
    """Fixture providing a temporary file path and cleanup mechanism."""
    path_str, temp_dir = setup_test_environment()
    yield path_str
    # Teardown: remove the temporary directory
    import shutil
    shutil.rmtree(temp_dir, ignore_errors=True)


# --- Test Cases for Successful Saving ---

def test_save_success_default(dataset, file_path):
    """Test that the dataset saves successfully with default flags."""
    # Add normal, non-constant data
    dataset.add_samplet("s1", [1.0, 2.0], 0.0)
    dataset.add_samplet("s2", [3.0, 4.0], 1.0)
    
    # Since the internal checks are stubbed to pass by default, this should succeed.
    dataset.save(file_path)
    
    # Verification: Check if the file exists and is readable
    assert os.path.exists(file_path)
    
    # Verification: Check if the pickled data is loadable (basic integrity check)
    with open(file_path, 'rb') as f:
        data = pickle.load(f)
    assert isinstance(data, tuple)
    assert len(data) > 0 # Check that data was actually saved

# --- Test Cases for IO Handling ---

def test_save_io_error(dataset, file_path):
    """Test that IOError is raised when saving fails (e.g., permission error)."""
    # Use a path that is likely invalid or inaccessible
    bad_path = "/nonexistent_root/test_fail.pkl"
    
    # Note: Depending on the OS/environment, this might require mocking os.open or permissions.
    # We assume attempting to save to a path that fails creation/writing will trigger the IOError.
    
    # For robustness in CI environments, we might need to mock the open() call,
    # but testing against a truly inaccessible path is the direct approach.
    with pytest.raises(PyradigmIOError) as excinfo:
        dataset.add_samplet("s1", [1.0], 0.0)
        dataset.save(bad_path)
        
    assert "Unable to save the dataset to file" in str(excinfo.value)


# --- Test Cases for Sanity Checks (Per Samplet) ---

@patch.object(TestDataset, '_check_for_constant_features_in_samplets')
def test_save_raises_on_constant_samplet(mock_check, dataset, file_path):
    """Test that ConstantValuesException is raised if a samplet is constant and flag is False."""
    # Set up data: A constant samplet (all zeros)
    const_feat_set = np.zeros((dataset._num_features, 1))
    dataset.add_samplet("all_zeros", const_feat_set, 0.0)
    
    # Force the internal check to raise the exception
    mock_check.side_effect = ConstantValuesException("Feature set is constant.")
    
    # Default flag is False, so the check should run and fail
    with pytest.raises(ConstantValuesException) as excinfo:
        dataset.save(file_path)
        
    assert "Feature set is constant" in str(excinfo.value)

@patch.object(TestDataset, '_check_for_constant_features_in_samplets')
def test_save_succeeds_when_constant_features_allowed(mock_check, dataset, file_path):
    """Test that saving succeeds when constant features are explicitly allowed."""
    
    # Set up data: A constant samplet
    const_feat_set = np.zeros((dataset._num_features, 1))
    dataset.add_samplet("all_zeros", const_feat_set, 0.0)
    
    # Force the internal check to raise the exception
    mock_check.side_effect = ConstantValuesException("Feature set is constant.")
    
    # Set flag to True, bypassing the check
    dataset.save(file_path, allow_constant_features=True)
    
    # Verification: Save succeeded
    assert os.path.exists(file_path)


# --- Test Cases for Sanity Checks (Across Samplets) ---

@patch.object(TestDataset, '_check_for_constant_features_across_samplets')
def test_save_raises_on_constant_features_across_samplets(mock_check, dataset, file_path):
    """Test that ConstantValuesException is raised if features are constant across samplets and flag is False."""
    
    # Add multiple samplets with identical feature vectors
    rand_feat = np.random.rand(dataset._num_features)
    for i in range(5):
        dataset.add_samplet(f"s{i}", rand_feat, i)
        
    # Force the internal check to raise the exception
    mock_check.side_effect = ConstantValuesException("Feature vector is constant across samplets.")
    
    # Default flag is False, so the check should run and fail
    with pytest.raises(ConstantValuesException) as excinfo:
        dataset.save(file_path)
        
    assert "Feature vector is constant" in str(excinfo.value)


@patch.object(TestDataset, '_check_for_constant_features_across_samplets')
def test_save_succeeds_when_constant_across_samplets_allowed(mock_check, dataset, file_path):
    """Test that saving succeeds when constancy across samplets is explicitly allowed."""
    
    # Add multiple samplets with identical feature vectors
    rand_feat = np.random.rand(dataset._num_features)
    for i in range(5):
        dataset.add_samplet(f"s{i}", rand_feat, i)
        
    # Force the internal check to raise the exception
    mock_check.side_effect = ConstantValuesException("Feature vector is constant across samplets.")
    
    # Set flag to True, bypassing the check
    dataset.save(file_path, allow_constant_features_across_samplets=True)
    
    # Verification: Save succeeded
    assert os.path.exists(file_path)


# --- Test Cases for Combined Scenarios ---

@patch.object(TestDataset, '_check_for_constant_features_in_samplets')
@patch.object(TestDataset, '_check_for_constant_features_across_samplets')
def test_save_checks_both_conditions(mock_check_across, mock_check_in, dataset, file_path):
    """Test that both sanity checks are performed when flags are False."""
    
    # Setup data: Constant across samplets
    rand_feat = np.random.rand(dataset._num_features)
    for i in range(5):
        dataset.add_samplet(f"s{i}", rand_feat, i)
        
    # Force both checks to fail
    mock_check_in.side_effect = ConstantValuesException("Samplet constant failure")
    mock_check_across.side_effect = ConstantValuesException("Across samplets constant failure")
    
    # The implementation runs check 1 then check 2. The first one that fails should raise.
    with pytest.raises(ConstantValuesException) as excinfo:
        dataset.save(file_path)
        
    # Assert that the first check (in samplets) was triggered and failed
    assert "Samplet constant failure" in str(excinfo.value)
    mock_check_in.assert_called_once()
    # The second check should not have run if the first one failed
    mock_check_across.assert_not_called()

@patch.object(TestDataset, '_check_for_constant_features_in_samplets')
@patch.object(TestDataset, '_check_for_constant_features_across_samplets')
def test_save_bypasses_both_conditions(mock_check_across, mock_check_in, dataset, file_path):
    """Test that both sanity checks are skipped when both flags are True."""
    
    # Setup data (doesn't matter if it's constant or not)
    dataset.add_samplet("s1", [1.0], 0.0)
    
    # Ensure the checks are configured to raise, but should not be called
    mock_check_in.side_effect = ConstantValuesException("Should not be called")
    mock_check_across.side_effect = ConstantValuesException("Should not be called")
    
    # Run save with both allowances enabled
    dataset.save(file_path, 
                 allow_constant_features=True, 
                 allow_constant_features_across_samplets=True)
    
    # Verification: Save succeeded and checks were bypassed
    assert os.path.exists(file_path)
    mock_check_in.assert_not_called()
    mock_check_across.assert_not_called()
