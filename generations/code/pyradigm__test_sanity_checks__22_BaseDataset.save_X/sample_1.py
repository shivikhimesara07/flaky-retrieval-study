from unittest.mock import patch, MagicMock
import pytest
import numpy as np
import os
import pickle
from collections.abc import ABC

# Imports from the project environment
from pyradigm.base import BaseDataset
from pyradigm.utils import ConstantValuesException
from os.path import join as pjoin

# --- Setup Mock BaseDataset for testing ---

class MockBaseDataset(BaseDataset):
    """
    A concrete mock class derived from BaseDataset to allow testing.
    We mock the internal check methods to control exception flow explicitly.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set up required attributes for save method logic
        self._num_features = 3
        self.num_samplets = 5
        self._data = np.random.rand(5, 3)
        self._targets = np.random.rand(5)
        self._description = "Mock"
        self._feature_names = ["f1", "f2", "f3"]
        self._attr = {}
        self._attr_dtype = {}
        self._dataset_attr = {}

    # Mock the internal check methods
    def _check_for_constant_features_in_samplets(self, data):
        # This method should raise ConstantValuesException if called
        raise ConstantValuesException("Simulated constant features in samplet")

    def _check_for_constant_features_across_samplets(self, data_matrix):
        # This method should raise ConstantValuesException if called
        raise ConstantValuesException("Simulated constant features across samplets")

    # Mock data_and_targets method used by the save function
    def data_and_targets(self):
        return self._data, self._targets, [f"id_{i}" for i in range(self.num_samplets)]

# --- Fixtures and Constants ---

@pytest.fixture
def dataset():
    """Provides a fresh instance of the mock dataset."""
    return MockBaseDataset()

@pytest.fixture
def tmp_file_path():
    """Provides a temporary file path for saving."""
    return "test_dataset_save.pkl"

# --- Tests ---

def test_save_success(dataset, tmp_file_path):
    """Test successful saving when no constraints are violated."""
    # We patch the internal check methods to ensure they do nothing
    with patch.object(dataset, '_check_for_constant_features_in_samplets') as mock_samplet_check, \
         patch.object(dataset, '_check_for_constant_features_across_samplets') as mock_feature_check:

        # Set flags to True to bypass checks (simulates clean data)
        dataset.allow_constant_features = True
        dataset.allow_constant_features_across_samplets = True

        # Should run without error
        dataset.save(tmp_file_path)

        # Assert checks were potentially called but didn't raise
        mock_samplet_check.assert_not_called()
        mock_feature_check.assert_not_called()

def test_save_successful_with_valid_data(dataset, tmp_file_path):
    """
    Test saving when features are valid (i.e., check methods are mocked to pass).
    This ensures the file writing process itself works.
    """
    # Patch internal checks to do nothing (simulating valid data)
    with patch.object(dataset, '_check_for_constant_features_in_samplets') as mock_samplet_check, \
         patch.object(dataset, '_check_for_constant_features_across_samplets') as mock_feature_check:

        # Set flags to False, but mock the check methods to prevent exceptions
        dataset.allow_constant_features = False
        dataset.allow_constant_features_across_samplets = False

        # Execute save
        dataset.save(tmp_file_path)

        # Verify file creation and contents (basic check)
        assert os.path.exists(tmp_file_path)
        
        # Optional: Check if the pickle file is readable
        try:
            with open(tmp_file_path, 'rb') as f:
                data = pickle.load(f)
            assert isinstance(data, tuple)
        except Exception as e:
            pytest.fail(f"Failed to unpickle the saved dataset: {e}")


def test_save_raises_on_constant_features_per_samplet(dataset, tmp_file_path):
    """
    Test that ConstantValuesException is raised when features are constant within a samplet.
    """
    # Set flags to default (False)
    dataset.allow_constant_features = False

    # Mock the feature check, but ensure the samplet check raises the exception
    with patch.object(dataset, '_check_for_constant_features_across_samplets') as mock_feature_check:
        with patch.object(dataset, '_check_for_constant_features_in_samplets') as mock_samplet_check:
            # Simulate the check failing
            mock_samplet_check.side_effect = ConstantValuesException("Samplet is constant")

            with pytest.raises(ConstantValuesException, match="Samplet is constant"):
                dataset.save(tmp_file_path)
            
            mock_samplet_check.assert_called_once()
            mock_feature_check.assert_not_called()


def test_save_raises_on_constant_features_across_samplets(dataset, tmp_file_path):
    """
    Test that ConstantValuesException is raised when features are constant across samplets.
    """
    # Set flags to default (False)
    dataset.allow_constant_features_across_samplets = False

    # Mock the samplet check, but ensure the feature check raises the exception
    with patch.object(dataset, '_check_for_constant_features_in_samplets') as mock_samplet_check:
        with patch.object(dataset, '_check_for_constant_features_across_samplets') as mock_feature_check:
            # Simulate the check failing
            mock_feature_check.side_effect = ConstantValuesException("Feature is constant")

            with pytest.raises(ConstantValuesException, match="Feature is constant"):
                dataset.save(tmp_file_path)

            mock_feature_check.assert_called_once()
            mock_samplet_check.assert_not_called()


def test_save_raises_ioerror_on_file_write_failure(dataset, tmp_file_path):
    """
    Test that IOError is raised if the underlying file operation fails.
    """
    # Ensure checks pass so we reach the file I/O logic
    with patch.object(dataset, '_check_for_constant_features_in_samplets') as mock_samplet_check, \
         patch.object(dataset, '_check_for_constant_features_across_samplets') as mock_feature_check:
        mock_samplet_check.return_value = None
        mock_feature_check.return_value = None
        
        # Mock the open function to raise an IOError
        with patch('builtins.open', side_effect=IOError("Permission denied")):
            with pytest.raises(IOError, match="Unable to save the dataset to file: Permission denied"):
                dataset.save(tmp_file_path)
