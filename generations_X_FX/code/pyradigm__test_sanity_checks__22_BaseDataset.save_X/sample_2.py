from inspect import signature
from collections.abc import Iterable
import numpy as np
import os
import pickle
from abc import ABC
from pytest import raises, fixture
from os.path import join as pjoin, realpath, dirname
from unittest.mock import patch, MagicMock

# Assuming these classes and exceptions exist in the project structure
from pyradigm.base import BaseDataset, ConstantValuesException, PyradigmException

# Helper mock class to simulate a derived dataset for testing BaseDataset methods
# We need to ensure it has the necessary attributes used by `save`
class MockDataset(BaseDataset):
    """A concrete implementation of BaseDataset for testing."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize required attributes if not provided by super().__init__
        self._data = []
        self._targets = []
        self._description = {}
        self._feature_names = []
        self._attr = {}
        self._attr_dtype = {}
        self._dataset_attr = {}
        self._num_features = 0
        self.num_samplets = 0

    def add_samplet(self, name, features, target):
        # Mock implementation to simulate data structure update
        self._data.append(features)
        self._targets.append(target)
        self.num_samplets += 1
        if not self._num_features:
            if features:
                self._num_features = features.shape[1]
        
    def del_samplet(self, name):
        # Mock deletion
        self.num_samplets = max(0, self.num_samplets - 1)

    def data_and_targets(self):
        """Mock implementation for internal dependency."""
        if not self._data:
            return np.array([]), np.array([]), []
        
        data_matrix = np.stack(self._data)
        targets = np.array(self._targets)
        id_list = [f"id_{i}" for i in range(self.num_samplets)]
        return data_matrix, targets, id_list

    # Mock the internal sanity check methods
    def _check_for_constant_features_in_samplets(self, data):
        # This is where the constant feature exception is raised
        if np.all(data == data[0, 0], axis=1) and data.shape[1] > 1:
             raise ConstantValuesException("Per samplet features are constant.")

    def _check_for_constant_features_across_samplets(self, data_matrix):
        # This is where the constant feature exception is raised
        # Check if any column is constant
        for j in range(data_matrix.shape[1]):
            if np.all(data_matrix[:, j] == data_matrix[0, j]):
                raise ConstantValuesException("Per feature across samplets is constant.")

# --- Fixtures and Setup ---

@fixture
def mock_ds():
    """Fixture providing a fresh MockDataset instance."""
    ds = MockDataset()
    # Initialize required metadata for a valid dataset
    ds._num_features = 3
    ds.num_samplets = 0
    return ds

@fixture
def temp_file_path():
    """Fixture providing a temporary file path."""
    temp_dir = dirname(realpath(__file__))
    file_path = pjoin(temp_dir, 'test_dataset.pkl')
    yield file_path
    # Clean up the file after the test
    if os.path.exists(file_path):
        os.remove(file_path)

# --- Test Cases ---

def test_save_success_happy_path(mock_ds, temp_file_path):
    """Test that saving succeeds when no constraints are violated."""
    
    # Add valid data
    mock_ds.add_samplet('s1', np.array([1.0, 2.0, 3.0]), 0)
    mock_ds.add_samplet('s2', np.array([4.0, 5.0, 6.0]), 1)

    # Since we are testing the save method, we must ensure the internal checks pass
    # For the mock, we ensure the data is non-constant
    with patch.object(mock_ds, '_check_for_constant_features_in_samplets') as mock_check_in:
        with patch.object(mock_ds, '_check_for_constant_features_across_samplets') as mock_check_across:
            mock_ds.save(temp_file_path)
            assert os.path.exists(temp_file_path)
            # Check that internal checks ran (even if they succeeded implicitly)
            mock_check_in.assert_called()
            mock_check_across.assert_called()

def test_save_ioerror_handling(mock_ds, temp_file_path):
    """Test that an IOError is raised if saving to disk fails."""
    
    # Use a path that typically doesn't allow writing (e.g., root directory on Linux/macOS
    # or a protected system directory, though mocking is safer)
    # We mock the open function to simulate an permission denied error
    with patch('builtins.open', side_effect=IOError("Permission denied")):
        with raises(IOError) as e:
            mock_ds.save('/non_existent/protected/path.pkl')
        assert 'Unable to save the dataset to file' in str(e.value)

# --- Per Samplet Checks (allow_constant_features) ---

def test_save_constant_features_per_samplet_failure(mock_ds, temp_file_path):
    """Test failure when a single samplet is constant and the check is enabled."""
    
    # Set up data to force the internal check to fail
    # Mock the data structure so that the internal check raises ConstantValuesException
    mock_ds._data = [np.array([1.0, 1.0, 1.0])]
    mock_ds.num_samplets = 1

    # The default behavior in the mock dataset is to raise ConstantValuesException
    with raises(ConstantValuesException) as e:
        mock_ds.save(temp_file_path, allow_constant_features=False)
    assert "Per samplet features are constant" in str(e.value)

def test_save_constant_features_per_samplet_success_if_allowed(mock_ds, temp_file_path):
    """Test success when a single samplet is constant but the check is disabled."""
    
    # Set up data to force the internal check to fail if not allowed
    mock_ds._data = [np.array([5.0, 5.0, 5.0])]
    mock_ds.num_samplets = 1

    # Disable the check
    with patch.object(mock_ds, '_check_for_constant_features_in_samplets') as mock_check_in:
        # We must patch the internal check to ensure the save proceeds successfully
        mock_check_in.side_effect = None 
        mock_ds.save(temp_file_path, allow_constant_features=True)
        assert os.path.exists(temp_file_path)

def test_save_constant_features_per_samplet_success_if_one_feature(mock_ds, temp_file_path):
    """Test that the per samplet check is skipped if there is only one feature."""
    mock_ds._num_features = 1
    mock_ds.num_samplets = 1
    mock_ds._data = [np.array([1.0])] # This samplet is constant, but should pass
    
    # We rely on the logic in the save method: if self._num_features > 1: check
    # Since we are mocking, we ensure the check doesn't run or fails gracefully
    with patch.object(mock_ds, '_check_for_constant_features_in_samplets') as mock_check_in:
        mock_ds.save(temp_file_path, allow_constant_features=False)
        mock_check_in.assert_not_called()
        assert os.path.exists(temp_file_path)

# --- Across Samplet Checks (allow_constant_features_across_samplets) ---

def test_save_constant_features_across_samplets_failure(mock_ds, temp_file_path):
    """Test failure when a feature is constant across multiple samplets and the check is enabled."""
    
    # Setup data: Column 0 is constant (e.g., all 2.0)
    data_matrix = np.array([
        [2.0, 1.0],
        [2.0, 5.0],
        [2.0, 8.0]
    ])
    mock_ds._data = [data_matrix[:, i] for i in range(data_matrix.shape[1])] # Simplified internal structure
    mock_ds.num_samplets = data_matrix.shape[0]
    mock_ds._num_features = data_matrix.shape[1]

    # We must mock the internal check to raise the exception
    with patch.object(mock_ds, '_check_for_constant_features_across_samplets') as mock_check_across:
        mock_check_across.side_effect = ConstantValuesException("Across samplets features are constant.")
        
        with raises(ConstantValuesException) as e:
            mock_ds.save(temp_file_path, allow_constant_features_across_samplets=False)
        assert "Per feature across samplets is constant" in str(e.value)

def test_save_constant_features_across_samplets_success_if_allowed(mock_ds, temp_file_path):
    """Test success when a feature is constant across multiple samplets but the check is disabled."""
    
    # Setup data to force the internal check to fail if not allowed
    data_matrix = np.array([
        [5.0, 1.0],
        [5.0, 5.0],
        [5.0, 8.0]
    ])
    mock_ds._data = [data_matrix[:, i] for i in range(data_matrix.shape[1])] 
    mock_ds.num_samplets = data_matrix.shape[0]
    mock_ds._num_features = data_matrix.shape[1]

    # Disable the check
    with patch.object(mock_ds, '_check_for_constant_features_across_samplets') as mock_check_across:
        # Mock the internal check to succeed
        mock_check_across.side_effect = None
        
        mock_ds.save(temp_file_path, allow_constant_features_across_samplets=True)
        assert os.path.exists(temp_file_path)

def test_save_constant_features_across_samplets_success_if_one_samplet(mock_ds, temp_file_path):
    """Test that the across samplet check is skipped if there is only one samplet."""
    mock_ds.num_samplets = 1
    mock_ds._num_features = 3
    mock_ds._data = [np.array([1.0, 2.0, 3.0])]
    
    # The logic in save method: if self.num_samplets > 1: check
    with patch.object(mock_ds, '_check_for_constant_features_across_samplets') as mock_check_across:
        mock_ds.save(temp_file_path, allow_constant_features_across_samplets=False)
        mock_check_across.assert_not_called()
        assert os.path.exists(temp_file_path)

# --- Combined Checks ---

def test_save_all_checks_off_success(mock_ds, temp_file_path):
    """Test successful saving when both checks are explicitly disabled."""
    mock_ds._data = [np.array([1.0, 1.0])]
    mock_ds.num_samplets = 1
    mock_ds._num_features = 2

    with patch.object(mock_ds, '_check_for_constant_features_in_samplets') as mock_check_in:
        with patch.object(mock_ds, '_check_for_constant_features_across_samplets') as mock_check_across:
            mock_check_in.side_effect = None
            mock_check_across.side_effect = None
            
            mock_ds.save(temp_file_path, 
                         allow_constant_features=True, 
                         allow_constant_features_across_samplets=True)
            assert os.path.exists(temp_file_path)

def test_save_fails_if_per_samplet_check_violated_and_across_samplet_check_is_fine(mock_ds, temp_file_path):
    """Test that the save operation fails if the per samplet check is violated."""
    
    # Setup data to violate per samplet check
    mock_ds._data = [np.array([1.0, 1.0])]
    mock_ds.num_samplets = 1
    mock_ds._num_features = 2

    with patch.object(mock_ds, '_check_for_constant_features_in_samplets') as mock_check_in:
        # Ensure the internal check raises the exception
        mock_check_in.side_effect = ConstantValuesException("Per samplet failure")
        
        # Ensure the other check is patched to pass
        with patch.object(mock_ds, '_check_for_constant_features_across_samplets') as mock_check_across:
            mock_check_across.side_effect = None
            
            with raises(ConstantValuesException):
                # Default behavior is False
                mock_ds.save(temp_file_path)
