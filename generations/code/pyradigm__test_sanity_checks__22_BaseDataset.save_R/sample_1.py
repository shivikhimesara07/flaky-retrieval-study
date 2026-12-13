import numpy as np
import os
import pickle
from abc import ABC
from pyradigm.base import BaseDataset, ConstantValuesException
from pytest import raises, mock
from typing import List, Any

# --- Setup Mocking for testing purposes ---
# Since we cannot easily instantiate BaseDataset directly due to ABC,
# we create a minimal mock class that simulates a fully initialized
# and populated dataset required for the save method to run.

class MockDataset(BaseDataset):
    """A concrete mock class inheriting from BaseDataset for testing save."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.num_samplets = 3
        self.num_features = 2
        self._data = np.array([
            [1.0, 10.0],
            [2.0, 20.0],
            [3.0, 30.0]
        ], dtype=np.float64)
        self._targets = np.array([0, 1, 0], dtype=np.int32)
        self._feature_names = ['F1', 'F2']
        self._description = {'meta': 'test'}
        self._attr = {}
        self._attr_dtype = {}
        self._dataset_attr = {}

    def data_and_targets(self):
        """Mock implementation for internal method call."""
        return self._data, self._targets, []

    def _check_for_constant_features_in_samplets(self, data):
        """Mock implementation: this method is expected to raise CVE if a constant row is found."""
        # For test control, we will manually set the state that leads to the exception
        # when testing specific scenarios.
        pass

    def _check_for_constant_features_across_samplets(self, data):
        """Mock implementation: this method is expected to raise CVE if a constant column is found."""
        pass

# --- Fixture Setup ---

def create_mock_dataset(data_matrix: np.ndarray, targets: np.ndarray) -> MockDataset:
    """Helper function to create a mock dataset with specified data."""
    ds = MockDataset()
    ds.num_features = data_matrix.shape[1]
    ds.num_samplets = data_matrix.shape[0]
    ds._data = data_matrix
    ds._targets = targets
    return ds

def test_save_success_basic():
    """Test that the save method successfully writes the state to disk."""
    # Setup a standard, non-problematic dataset
    data = np.random.rand(5, 3)
    targets = np.random.rand(5)
    ds = create_mock_dataset(data, targets)
    
    temp_file = 'test_ds_success.pkl'
    
    # Run save
    ds.save(temp_file)

    # Verification: Check if the file exists and is readable
    assert os.path.exists(temp_file)
    
    # Verification: Load the file back and check if basic attributes exist
    reloaded_ds = None
    try:
        # Note: We must manually handle the loading process since BaseDataset doesn't expose a public load method
        with open(temp_file, 'rb') as f:
            # The saved tuple structure is:
            # (self._data, self._targets, self._dtype, self._target_type, self._description,
            #  self._num_features, self._feature_names, self._attr, self._attr_dtype, self._dataset_attr)
            data, targets, dtype, target_type, desc, num_features, feat_names, attr, attr_dtype, dataset_attr = pickle.load(f)
        
        # Create a minimal mock object based on the loaded data to check integrity
        class LoadedMock:
            def __init__(self, data, targets, num_features, feat_names, dtype):
                self._data = data
                self._targets = targets
                self._num_features = num_features
                self._feature_names = feat_names
                self._dtype = dtype

        reloaded_ds = LoadedMock(data, targets, num_features, feat_names, dtype)
        
        # Check data integrity (simple check)
        assert np.allclose(reloaded_ds._data, ds._data)
        assert reloaded_ds.num_samplets == ds.num_samplets
        
    finally:
        # Cleanup
        if os.path.exists(temp_file):
            os.remove(temp_file)


def test_save_io_error():
    """Test that IOError is raised if the file cannot be saved."""
    ds = MockDataset()
    
    # Use a path that is guaranteed to be inaccessible or invalid for writing
    # e.g., trying to write to a read-only system directory (if possible) or a path with invalid characters.
    # We simulate a failure by writing to a directory that is not a file.
    invalid_path = os.path.join(os.getcwd(), 'nonexistent_directory_as_file')

    # Mock open() to raise an OSError (which is caught and re-raised as IOError in the function)
    with mock.patch('builtins.open', side_effect=IOError('Permission denied')):
        with raises(IOError) as excinfo:
            ds.save(invalid_path)
        
        # Check the error message content
        assert 'Unable to save the dataset to file' in str(excinfo.value)


def test_save_constant_features_per_samplet_raises():
    """
    Test Case: Sanity check #1 failure (constant row/samplet).
    This triggers the internal check and should raise ConstantValuesException.
    """
    # Setup data where one samplet is all zeros (a constant row)
    # Data: [ [1, 2], [0, 0], [3, 4] ]
    data = np.array([[1.0, 2.0], [0.0, 0.0], [3.0, 4.0]])
    targets = np.array([0, 0, 1])
    ds = create_mock_dataset(data, targets)

    temp_file = 'test_ds_cve_row.pkl'
    
    # We must mock the internal check function to force the exception,
    # as the provided MockDataset does not contain the real logic.
    # We simulate the behavior of the underlying implementation.
    def mock_check_row(self, data):
        # In a real scenario, this check would find the [0, 0] row and raise CVE.
        raise ConstantValuesException("Constant features found in a single samplet.")

    ds._check_for_constant_features_in_samplets = mock_check_row
    
    with raises(ConstantValuesException) as excinfo:
        # Since we are forcing the exception via the mock, the save method should halt before pickling.
        ds.save(temp_file)

    # Cleanup
    if os.path.exists(temp_file):
        os.remove(temp_file)


def test_save_constant_features_across_samples_raises():
    """
    Test Case: Sanity check #2 failure (constant column/feature).
    This triggers the internal check and should raise ConstantValuesException.
    """
    # Setup data where one feature (column 0) is constant across all samples
    # Data: [ [5, 10], [5, 20], [5, 30] ]
    data = np.array([[5.0, 10.0], [5.0, 20.0], [5.0, 30.0]])
    targets = np.array([0, 1, 0])
    ds = create_mock_dataset(data, targets)

    temp_file = 'test_ds_cve_col.pkl'

    # We must mock the internal check function to force the exception.
    def mock_check_col(self, data):
        # In a real scenario, this check would find the constant '5' column and raise CVE.
        raise ConstantValuesException("Constant features found across multiple samplets.")

    ds._check_for_constant_features_across_samples_ = mock_check_col

    with raises(ConstantValuesException) as excinfo:
        ds.save(temp_file)
    
    # Cleanup
    if os.path.exists(temp_file):
        os.remove(temp_file)


def test_save_sanity_checks_are_bypassed():
    """Test that if the flags are set to True, the sanity checks are skipped."""
    
    # Setup a problem dataset (constant row and constant column)
    data = np.array([[5.0, 10.0], [5.0, 20.0], [5.0, 30.0]])
    targets = np.array([0, 1, 0])
    ds = create_mock_dataset(data, targets)
    
    temp_file = 'test_ds_bypassed.pkl'

    # We must mock the internal checks to ensure they are *not* called, 
    # but since we are testing the logic flow of `save`, we rely on the fact
    # that if the method is called, the flags must have protected it.
    
    # To prove the checks are bypassed, we use a mock on the checks themselves.
    with mock.patch.object(ds, '_check_for_constant_features_in_samplets') as mock_check_row, \
         mock.patch.object(ds, '_check_for_constant_features_across_samples_') as mock_check_col:
        
        # Run save with both flags True
        ds.save(temp_file,
                 allow_constant_features=True,
                 allow_constant_features_across_samplets=True)
        
        # Assert that the checks were never called
        mock_check_row.assert_not_called()
        mock_check_col.assert_not_called()
        
        # Assert that the file was successfully created
        assert os.path.exists(temp_file)

    # Cleanup
    if os.path.exists(temp_file):
        os.remove(temp_file)
