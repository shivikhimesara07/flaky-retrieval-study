import numpy as np
import os
import shutil
import pickle
from abc import ABC
from unittest.mock import patch, MagicMock

# Import the function under test
from pyradigm.base import BaseDataset
from pyradigm.utils import PyradigmException, ConstantValuesException

# --- Mocking/Setup ---
# Since we are testing BaseDataset, we need a concrete implementation 
# that mimics the necessary internal state required by the save method.

class MockBaseDataset(BaseDataset):
    """A minimal subclass used for testing BaseDataset.save."""
    def __init__(self, *args, **kwargs):
        # Call the real __init__ to set up base attributes (even if incomplete)
        super().__init__(*args, **kwargs) 
        self._data = []  # Simulating the feature matrix storage
        self._targets = [] # Simulating target storage
        self._num_features = 2
        self.num_samplets = 10
        self._feature_names = ['F1', 'F2']
        self._description = {}
        self._attr = {}
        self._attr_dtype = {}
        self._dataset_attr = {}

    # Implement the methods that BaseDataset.save calls
    def _check_for_constant_features_in_samplets(self, data):
        """Mock implementation to raise the expected exception."""
        # This mock allows us to control when the exception happens
        if self._data[0][0] == 0:
            raise ConstantValuesException("Samplet check failed")

    def _check_for_constant_features_across_samplets(self, data_matrix):
        """Mock implementation to raise the expected exception."""
        if self._data[0][0] == 0:
            raise ConstantValuesException("Across-samplet check failed")
        
    def data_and_targets(self):
        """Mock implementation of data retrieval."""
        # Return dummy data to satisfy the save method call
        return self._data, self._targets, [1, 2]


@patch('pyradigm.base.pickle.dump')
def test_save_successful_serialization(mock_pickle_dump):
    """Test that save completes successfully when all checks pass."""
    
    ds = MockBaseDataset()
    
    # Ensure the mock checks do not raise exceptions
    ds._data = np.array([[1, 2], [3, 4]]) 
    
    result = ds.save("test_path.pkl")
    
    assert result is None
    # Verify that pickle.dump was called
    mock_pickle_dump.assert_called_once()
    
@patch('pyradigm.base.pickle.dump')
def test_save_io_error_handling(mock_pickle_dump):
    """Test that save raises IOError if file writing fails."""
    
    ds = MockBaseDataset()
    
    # Configure the mock to raise an OSError (which is often wrapped by IOError)
    mock_pickle_dump.side_effect = OSError("Permission denied")
    
    with pytest.raises(IOError) as excinfo:
        ds.save("unwritable_path.pkl")
    
    assert "Unable to save the dataset to file" in str(excinfo.value)


@patch('pyradigm.base.BaseDataset._check_for_constant_features_in_samplets')
@patch('pyradigm.base.BaseDataset._check_for_constant_features_across_samplets')
def test_constant_features_in_samplet_check_is_run(mock_check_across, mock_check_in):
    """Test that the per-samplet check runs when enabled and fails."""
    
    ds = MockBaseDataset()
    
    # Set state to trigger the check failure
    ds._data = np.array([[0, 0]]) 

    # Simulate the internal check raising the exception
    mock_check_in.side_effect = ConstantValuesException("Test failure")
    
    # Since the checks are run sequentially, we expect the failure here
    with pytest.raises(ConstantValuesException):
        # We ensure the across-samplet check is never called if the first one fails
        ds.save("test_path.pkl") 
        
    mock_check_in.assert_called_once()
    mock_check_across.assert_not_called()


@patch('pyradigm.base.BaseDataset._check_for_constant_features_across_samplets')
def test_constant_features_across_samplets_check_is_run(mock_check_across):
    """Test that the across-samplet check runs when enabled and fails."""

    ds = MockBaseDataset()
    
    # We must ensure the in-samplet check passes (i.e., it doesn't raise)
    # To achieve this, we rely on the default MockBaseDataset state (which doesn't raise)
    # We simulate the internal check raising the exception
    
    mock_check_across.side_effect = ConstantValuesException("Test failure")
    
    # Check 1 (in samplet) is implicitly passed, Check 2 (across samplets) fails
    with pytest.raises(ConstantValuesException):
        ds.save("test_path.pkl")
    
    # We cannot easily verify the in-samplet check was called without mocking it, 
    # but we can ensure the across-samplet check was called.
    mock_check_across.assert_called_once()


@patch('pyradigm.base.BaseDataset._check_for_constant_features_in_samplets')
@patch('pyradigm.base.BaseDataset._check_for_constant_features_across_samplets')
def test_checks_are_skipped_if_flags_are_true(mock_check_across, mock_check_in):
    """Test that checks are skipped when both flags are set to True."""
    
    ds = MockBaseDataset()
    
    # Set data that *would* cause an error if checks ran
    ds._data = np.array([[0, 0]]) 

    # Set both flags to True
    ds.allow_constant_features = True
    ds.allow_constant_features_across_samplets = True
    
    # Save should succeed without calling the checks
    ds.save("test_path.pkl")
    
    mock_check_in.assert_not_called()
    mock_check_across.assert_not_called()


def test_edge_case_single_feature(ds_setup):
    """Test logic flow when there is only one feature."""
    
    # Note: Since we cannot directly access _num_features from the mock 
    # setup without breaking encapsulation, we assume the mock handles this.
    # The save method relies on `if self._num_features > 1:`
    
    # Create a minimal dataset where num_features = 1
    class SingleFeatureDataset(MockBaseDataset):
        def __init__(self):
            super().__init__()
            self._num_features = 1
            
    ds = SingleFeatureDataset()
    
    # The first check (in samplet) should be skipped because _num_features <= 1
    # The second check (across samples) should run if num_samplets > 1
    
    # We patch the internal check to ensure it runs or doesn't.
    with patch.object(ds, '_check_for_constant_features_in_samplets') as mock_in:
        ds.save("test_path.pkl")
        mock_in.assert_not_called()


def test_edge_case_single_samplet(ds_setup):
    """Test logic flow when there is only one samplet."""
    
    class SingleSampletDataset(MockBaseDataset):
        def __init__(self):
            super().__init__()
            self.num_samplets = 1
            
    ds = SingleSampletDataset()
    
    # The second check (across samples) should be skipped because num_samplets <= 1
    
    # We patch the internal check to ensure it runs or doesn't.
    with patch.object(ds, '_check_for_constant_features_across_samplets') as mock_across:
        ds.save("test_path.pkl")
        mock_across.assert_not_called()
