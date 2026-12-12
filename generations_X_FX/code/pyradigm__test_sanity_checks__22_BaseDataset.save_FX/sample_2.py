import os
import pickle
import numpy as np
from unittest.mock import MagicMock, patch
from collections.abc import ABC
from pytest import raises

# Importing the function under test and related classes
from pyradigm.base import BaseDataset

# --- Mocking Dependencies ---

# We define a concrete mock class inheriting from BaseDataset for testing
class MockDataset(BaseDataset):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set attributes needed by the save method that aren't initialized in ABC __init__
        self._data = np.array([[1, 2], [3, 4]])
        self._targets = np.array([0, 1])
        self._dtype = np.float32
        self._target_type = lambda x: x
        self._description = "Test"
        self._num_features = 2
        self._feature_names = ["F1", "F2"]
        self._attr = {}
        self._attr_dtype = None
        self._dataset_attr = None
        self.num_samplets = self._data.shape[0]

    # Mock methods called by save()
    def _check_for_constant_features_in_samplets(self, data):
        # Default behavior for the mock: always raise the exception
        raise ConstantValuesException("Constant features found in samplet.")

    def _check_for_constant_features_across_samplets(self, data_matrix):
        # Default behavior for the mock: always raise the exception
        raise ConstantValuesException("Constant features found across samplets.")
    
    def data_and_targets(self):
        return self._data, self._targets, []

# --- Test Suite ---

def test_save_success_no_checks(mock_dataset):
    """Tests successful saving when checks are bypassed or pass (no exceptions raised)."""
    # Ensure the mock checks are patched to do nothing (i.e., they pass)
    mock_dataset._check_for_constant_features_in_samplets = MagicMock()
    mock_dataset._check_for_constant_features_across_samplets = MagicMock()

    # Mock the file system interactions
    with patch('os.path.abspath', return_value='/mock/path/file.pkl') as mock_abspath, \
         patch('builtins.open', MagicMock()) as mock_open:

        result = mock_dataset.save('dummy_path.pkl')

        # Assertions
        mock_abspath.assert_called_once_with('dummy_path.pkl')
        mock_open.assert_called_once_with('/mock/path/file.pkl', 'wb')
        
        # Check if pickle.dump was called
        mock_open().write.assert_called() # Check that the file handler was used

def test_save_ioerror_handling(mock_dataset):
    """Tests that IOError during saving is caught and re-raised correctly."""
    with patch('os.path.abspath', return_value='/mock/path/file.pkl') as mock_abspath, \
         patch('builtins.open', side_effect=IOError("Permission denied")) as mock_open:

        with raises(IOError) as excinfo:
            mock_dataset.save('dummy_path.pkl')

        # Verify the raised exception matches the expected format
        assert 'Unable to save the dataset to file' in str(excinfo.value)
        assert 'Permission denied' in str(excinfo.value)

def test_save_internal_check_constant_features_per_samplet(mock_dataset):
    """
    Tests that the first sanity check (per samplet) is triggered and fails
    when allow_constant_features is False.
    """
    # Reset mocks for isolation
    mock_dataset._check_for_constant_features_across_samplets = MagicMock()
    
    # Set the internal check to raise the specific exception
    mock_dataset._check_for_constant_features_in_samplets = MagicMock(
        side_effect=ConstantValuesException("Internal constant feature failure")
    )

    with patch('os.path.abspath', return_value='/mock/path/file.pkl'):
        with raises(ConstantValuesException):
            mock_dataset.save('dummy_path.pkl', allow_constant_features=False)
        
        # Ensure only the internal check was called
        mock_dataset._check_for_constant_features_in_samplets.assert_called_once()
        mock_dataset._check_for_constant_features_across_samplets.assert_not_called()

def test_save_internal_check_constant_features_across_samplets(mock_dataset):
    """
    Tests that the second sanity check (across samplets) is triggered and fails
    when allow_constant_features_across_samplets is False.
    """
    # Reset mocks for isolation
    mock_dataset._check_for_constant_features_in_samplets = MagicMock()

    # Set the internal check to raise the specific exception
    mock_dataset._check_for_constant_features_across_samplets = MagicMock(
        side_effect=ConstantValuesException("Internal constant across samplet failure")
    )
    
    # Set num_samplets > 1 to ensure the check is attempted
    mock_dataset.num_samplets = 5
    mock_dataset._data = np.random.rand(5, 2)

    with patch('os.path.abspath', return_value='/mock/path/file.pkl'):
        with raises(ConstantValuesException):
            mock_dataset.save('dummy_path.pkl', allow_constant_features_across_samplets=False)

        # Ensure only the cross-samplet check was called
        mock_dataset._check_for_constant_features_across_samplets.assert_called_once()
        mock_dataset._check_for_constant_features_in_samplets.assert_not_called()

def test_save_bypass_internal_check(mock_dataset):
    """Tests successful save when constant features exist but are allowed."""
    # Set the internal check to raise the exception
    mock_dataset._check_for_constant_features_in_samplets = MagicMock(
        side_effect=ConstantValuesException("Should have been caught but was bypassed")
    )
    
    # Allow the constant features
    with patch('os.path.abspath', return_value='/mock/path/file.pkl'):
        # The method should run without raising the exception
        mock_dataset.save('dummy_path.pkl', allow_constant_features=True)
        
        # Verify the check was called, but did not raise (which means the flag handled the flow)
        mock_dataset._check_for_constant_features_in_samplets.assert_called_once()

def test_save_bypass_cross_samplet_check(mock_dataset):
    """Tests successful save when constant features exist across samplets but are allowed."""
    # Set the cross-samplet check to raise the exception
    mock_dataset._check_for_constant_features_across_samplets = MagicMock(
        side_effect=ConstantValuesException("Should have been caught but was bypassed")
    )
    
    # Allow the constant features across samplets
    with patch('os.path.abspath', return_value='/mock/path/file.pkl'):
        # The method should run without raising the exception
        mock_dataset.save('dummy_path.pkl', allow_constant_features_across_samplets=True)

        # Verify the check was called, but did not raise
        mock_dataset._check_for_constant_features_across_samplets.assert_called_once()
