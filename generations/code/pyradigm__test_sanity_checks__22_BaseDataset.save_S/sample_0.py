import os
import pickle
import numpy as np
import tempfile
from unittest.mock import MagicMock, patch, call
from pyradigm.base import BaseDataset
from abc import ABC

# Helper class to create a mockable BaseDataset instance
# We inherit from ABC to ensure we can instantiate it, 
# but we must mock all the non-constructor attributes used by save().
class MockDataset(BaseDataset):
    """A mock subclass of BaseDataset for testing save functionality."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize all attributes used by the save method
        self._data = np.zeros((10, 5))
        self._targets = np.zeros(10)
        self._dtype = np.float64
        self._target_type = lambda x: x
        self._description = "Mock Desc"
        self._num_features = 5
        self._feature_names = ['f1', 'f2', 'f3', 'f4', 'f5']
        self._attr = {}
        self._attr_dtype = np.float64
        self._dataset_attr = {}
        self.num_samplets = 10

    def _check_for_constant_features_in_samplets(self, data):
        """Mock implementation: Assume this check passes unless explicitly mocked otherwise."""
        pass

    def _check_for_constant_features_across_samplets(self, data_matrix):
        """Mock implementation: Assume this check passes unless explicitly mocked otherwise."""
        pass

    def data_and_targets(self):
        """Mock implementation required by save()."""
        return self._data, self._targets, [1] * self.num_samplets

def test_save_success_default(tmp_path):
    """Test successful saving of the dataset using default parameters."""
    
    # Setup
    dataset = MockDataset()
    file_path = tmp_path / "test_dataset_default.pyradigm"
    
    # Execution
    try:
        dataset.save(str(file_path))
    except IOError as e:
        assert False, f"Save failed unexpectedly: {e}"
    
    # Assertion
    assert os.path.exists(file_path)
    
    # Verification of contents (optional, but good practice: check if the file is readable)
    with open(file_path, 'rb') as f:
        content = pickle.load(f)
    
    assert content[0] is dataset._data
    assert len(content) > 5 # Check that key state variables were saved

def test_save_success_allow_constant_features(tmp_path):
    """Test successful saving when allowing constant features per samplet."""
    
    # Setup
    dataset = MockDataset()
    file_path = tmp_path / "test_dataset_constant_features.pyradigm"
    
    # Execution
    try:
        dataset.save(str(file_path), allow_constant_features=True)
    except IOError as e:
        assert False, f"Save failed unexpectedly: {e}"
    
    # Assertion
    assert os.path.exists(file_path)

def test_save_success_allow_constant_features_across_samples(tmp_path):
    """Test successful saving when allowing constant features across samples."""
    
    # Setup
    dataset = MockDataset()
    file_path = tmp_path / "test_dataset_constant_across_samples.pyradigm"
    
    # Execution
    try:
        dataset.save(str(file_path), allow_constant_features_across_samplets=True)
    except IOError as e:
        assert False, f"Save failed unexpectedly: {e}"

def test_save_io_error(tmp_path):
    """Test handling of IOError during the file writing process."""
    
    # Setup
    dataset = MockDataset()
    
    # Use a path that is known to be inaccessible (e.g., root directory on certain systems, 
    # or a path where permissions are guaranteed to be denied)
    # For maximum compatibility, we mock the 'open' function to raise the error
    
    # We use a temporary file name but patch 'open'
    bad_file_path = tempfile.gettempdir() + "/nonexistent_parent/test_save_fail.pyradigm"

    # Mock open() to raise an IOError (or OSError, which often manifests as IOError in Python 2/3 compatibility)
    with patch('builtins.open', MagicMock()) as mock_open:
        mock_open.side_effect = IOError("Permission denied or disk full")
        
        # Execution and Assertion
        with pytest.raises(IOError) as excinfo:
            dataset.save(bad_file_path)
        
        assert "Unable to save the dataset to file" in str(excinfo.value)
        assert "Permission denied or disk full" in str(excinfo.value)

def test_save_absolute_path_resolution(tmp_path):
    """Test that the file path is correctly resolved to an absolute path."""
    
    # Setup
    dataset = MockDataset()
    
    # Create a relative path that points to the temporary directory
    relative_path = "temp_file.pyradigm"
    
    # Execution
    try:
        dataset.save(relative_path)
    except IOError:
        # If the save fails because the directory doesn't exist, that's fine, 
        # but we check if the internal logic used os.path.abspath correctly.
        pass 

    # Since the internal implementation uses os.path.abspath, 
    # we check the behavior by spying on the file opening mechanism.
    
    # We mock the open process and check the arguments passed to it.
    with patch('builtins.open', MagicMock()) as mock_open:
        dataset_local_copy = MockDataset() # Need a new instance for the patch context
        
        # Execution
        dataset_local_copy.save("some_relative_path.pyradigm")
        
        # Assertion: Check if the path passed to open was an absolute path
        # The `open` function is called inside the `with open(file_path, 'wb') as df:` block.
        
        # The mock_open call arguments are (file_path, mode). We check the first arg (file_path).
        args, _ = mock_open.call_args
        saved_path = args[0]
        
        assert os.path.isabs(saved_path)


@patch('pyradigm.base.BaseDataset._check_for_constant_features_in_samplets')
@patch('pyradigm.base.BaseDataset._check_for_constant_features_across_samples')
def test_save_sanity_check_flow(
    mock_check_across, 
    mock_check_in, 
    tmp_path):
    """Test the sequential execution flow of the sanity checks."""
    
    # Setup
    dataset = MockDataset()
    file_path = tmp_path / "test_flow.pyradigm"

    # Case 1: Default (both checks run)
    dataset.save(str(file_path))
    mock_check_in.assert_called_once()
    mock_check_across.assert_called_once()

    # Reset mocks for next check
    mock_check_in.reset_mock()
    mock_check_across.reset_mock()

    # Case 2: allow_constant_features=True (skip per samplet check)
    dataset.save(str(file_path), allow_constant_features=True)
    mock_check_in.assert_not_called()
    mock_check_across.assert_called_once()

    # Reset mocks
    mock_check_in.reset_mock()
    mock_check_across.reset_mock()

    # Case 3: allow_constant_features_across_samples=True (skip across samples check)
    dataset.save(str(file_path), allow_constant_features_across_samples=True)
    mock_check_in.assert_called_once()
    mock_check_across.assert_not_called()
