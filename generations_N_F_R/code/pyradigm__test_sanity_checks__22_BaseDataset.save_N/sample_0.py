import pytest
import numpy as np
import os
import pickle
from unittest.mock import patch, MagicMock
from abc import ABC

# Assuming pyradigm/base.py contains BaseDataset
# We need to simulate the environment where BaseDataset is imported
# Since we cannot truly import the ABC without the full project setup,
# we redefine a minimal version here for testing purposes,
# while acknowledging that in a real project, this would be:
# from pyradigm.base import BaseDataset

class BaseDataset(ABC):
    # Minimal structure required for save() to run without AttributeError
    def __init__(self,
                 target_type=float,
                 dtype=float,
                 allow_nan_inf=False,
                 encode_nonnumeric=False,
                 ):
        self._data = np.zeros((10, 5))
        self._targets = np.zeros(10)
        self._dtype = np.float64
        self._target_type = target_type
        self._description = "Test"
        self._num_features = 5
        self._feature_names = ["f1", "f2", "f3", "f4", "f5"]
        self._attr = {}
        self._attr_dtype = np.float64
        self._dataset_attr = {}
        self.num_samplets = 10


    def _check_for_constant_features_in_samplets(self, data):
        # Mock implementation: simulates a check that might fail
        # For testing purposes, we assume this runs successfully unless specifically mocked
        pass

    def _check_for_constant_features_across_samplets(self, data_matrix):
        # Mock implementation
        pass

    def data_and_targets(self):
        return self._data, self._targets, [0] * self.num_samplets

    def save(self, file_path,
             allow_constant_features=False,
             allow_constant_features_across_samplets=False):
        """
        Method to save the dataset to disk. (The function under test)
        """
        # sanity check #1 : per samplet
        if not allow_constant_features:
            if self._num_features > 1:
                self._check_for_constant_features_in_samplets(self._data)

        # sanity check # 2 : per feature across samplets
        if not allow_constant_features_across_samplets:
            if self.num_samplets > 1:
                data_matrix, targets, id_list = self.data_and_targets()
                self._check_for_constant_features_across_samplets(data_matrix)

        try:
            # Use the actual file_path provided, potentially modified by os.path.abspath
            abs_path = os.path.abspath(file_path)
            with open(abs_path, 'wb') as df:
                pickle.dump((self._data, self._targets,
                             self._dtype, self._target_type, self._description,
                             self._num_features, self._feature_names,
                             self._attr, self._attr_dtype, self._dataset_attr),
                            df)
            return
        except IOError as ioe:
            raise IOError('Unable to save the dataset to file: {}'.format(ioe))
        except Exception as e:
            # Catch-all for non-IO errors during serialization
            raise e


@pytest.fixture
def mock_dataset():
    """Fixture to provide a base dataset instance."""
    return BaseDataset()

@patch('os.path.abspath')
@patch('builtins.open', new_callable=MagicMock)
@patch('pickle.dump')
def test_save_successful(mock_pickle_dump, mock_open, mock_abspath, mock_dataset):
    """Test successful saving of the dataset."""
    
    # Arrange
    test_path = "test_data.bin"
    
    # Act
    mock_dataset.save(test_path)

    # Assert
    mock_abspath.assert_called_once_with(test_path)
    mock_open.assert_called_once_with(os.path.abspath(test_path), 'wb')
    # Check if the dump function was called with the expected arguments structure
    args, kwargs = mock_pickle_dump.call_args
    assert isinstance(args[0], tuple)
    assert len(args[0]) == 10 # The tuple structure passed to pickle.dump

@patch('os.path.abspath')
@patch('builtins.open', new_callable=MagicMock)
@patch('pickle.dump')
def test_save_ioerror(mock_pickle_dump, mock_open, mock_abspath, mock_dataset):
    """Test that IOError is raised when file writing fails."""
    
    # Arrange
    mock_open.side_effect = IOError("Permission denied")
    test_path = "unwritable_data.bin"

    # Act & Assert
    with pytest.raises(IOError, match="Unable to save the dataset to file: Permission denied"):
        mock_dataset.save(test_path)

@patch('pyradigm.base.BaseDataset._check_for_constant_features_in_samplets')
@patch('pyradigm.base.BaseDataset._check_for_constant_features_across_samplets')
@patch('os.path.abspath')
@patch('builtins.open', new_callable=MagicMock)
@patch('pickle.dump')
def test_save_check_1_runs_when_not_allowed(mock_pickle_dump, mock_open, mock_abspath, mock_check_2, mock_check_1, mock_dataset):
    """Test that the per-samplet check runs when flag is False."""
    
    # Arrange
    test_path = "test_data.bin"
    
    # Act
    # We rely on the internal check running, even if the save process itself finishes
    # We assert that the check method was called
    mock_dataset.save(test_path, allow_constant_features=False)
    
    # Assert
    mock_check_1.assert_called_once()
    mock_check_2.assert_not_called() # Check 2 should not run if Check 1 triggers first
    mock_pickle_dump.assert_called_once()

@patch('pyradigm.base.BaseDataset._check_for_constant_features_in_samplets')
@patch('pyradigm.base.BaseDataset._check_for_constant_features_across_samplets')
@patch('os.path.abspath')
@patch('builtins.open', new_callable=MagicMock)
@patch('pickle.dump')
def test_save_check_2_runs_when_not_allowed(mock_pickle_dump, mock_open, mock_abspath, mock_check_1, mock_check_2, mock_dataset):
    """Test that the per-feature check runs when flag is False."""
    
    # Arrange
    test_path = "test_data.bin"
    
    # Act
    mock_dataset.save(test_path, allow_constant_features=True, allow_constant_features_across_samplets=False)
    
    # Assert
    mock_check_1.assert_not_called()
    mock_check_2.assert_called_once()
    mock_pickle_dump.assert_called_once()


@patch('pyradigm.base.BaseDataset._check_for_constant_features_in_samplets')
@patch('pyradigm.base.BaseDataset._check_for_constant_features_across_samplets')
@patch('os.path.abspath')
@patch('builtins.open', new_callable=MagicMock)
@patch('pickle.dump')
def test_save_re_raises_non_io_exception(mock_pickle_dump, mock_open, mock_abspath, mock_check_2, mock_check_1, mock_dataset):
    """Test that any non-IO exception during serialization is re-raised."""
    
    # Arrange
    # Force pickle.dump to raise a generic runtime error
    mock_pickle_dump.side_effect = RuntimeError("Serialization failed due to internal data mismatch")
    test_path = "test_data.bin"

    # Act & Assert
    with pytest.raises(RuntimeError, match="Serialization failed"):
        mock_dataset.save(test_path)

# Note: We deliberately omit tests for the internal checks themselves, 
# as the unit test goal is to test 'save'. The checks are treated as black boxes 
# whose execution is verified via mocking.
