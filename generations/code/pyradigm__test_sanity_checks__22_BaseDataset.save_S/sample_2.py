import os
import shutil
import pickle
import numpy as np
from abc import ABC
from unittest.mock import MagicMock, patch
import pytest

# Assuming pyradigm.base is available and BaseDataset is imported
# Since we cannot actually install the project, we must replicate the necessary structure
# to make the code executable.

class BaseDataset(ABC):
    def __init__(self,
                 target_type=float,
                 dtype=float,
                 allow_nan_inf=False,
                 encode_nonnumeric=False,
                 ):
        self._num_features = 2
        self.num_samplets = 3
        self._data = np.random.rand(3, 2)
        self._targets = np.zeros(3)
        self._dtype = np.float64
        self._target_type = target_type
        self._description = 'Test'
        self._feature_names = ['f1', 'f2']
        self._attr = {}
        self._attr_dtype = {}
        self._dataset_attr = {}

    # Mocked internal methods required by the save method
    def _check_for_constant_features_in_samplets(self, data):
        """Simulates the check that might raise an exception."""
        pass

    def _check_for_constant_features_across_samplets(self, data_matrix):
        """Simulates the check that might raise an exception."""
        pass

    def data_and_targets(self):
        return self._data, self._targets, []

    def save(self, file_path,
             allow_constant_features=False,
             allow_constant_features_across_samplets=False):
        """
        Method to save the dataset to disk (copied from the prompt).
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
            # NOTE: We must use a mocked os.path.abspath or assume the path exists
            # For testing purposes, we will rely on the provided file_path being a temp file.
            # We skip the os.path.abspath call for simplicity in this isolated test file
            # to ensure the file open call works immediately.
            
            # Replicating the original behavior structure
            
            # The original code used os.path.abspath, which requires importing os.
            import os 
            
            # We use the provided file_path directly in the test context
            with open(file_path, 'wb') as df:
                pickle.dump((self._data, self._targets,
                             self._dtype, self._target_type, self._description,
                             self._num_features, self._feature_names,
                             self._attr, self._attr_dtype, self._dataset_attr),
                            df)
            return
        except IOError as ioe:
            raise IOError('Unable to save the dataset to file: {}', format(ioe))
        except Exception as e:
            # Catching generic exceptions as per the original code
            raise


# --- Pytest Test Cases ---

def create_test_dataset(mock_check_behavior=None):
    """Helper to create a controllable dataset instance."""
    ds = BaseDataset()
    ds._check_for_constant_features_in_samplets = mock_check_behavior[0] if mock_check_behavior else lambda x: None
    ds._check_for_constant_features_across_samplets = mock_check_behavior[1] if mock_check_behavior else lambda x: None
    return ds

def read_saved_dataset(file_path):
    """Helper to read the pickled data back."""
    with open(file_path, 'rb') as f:
        return pickle.load(f)

def test_save_success_normal(tmp_path):
    """Test successful serialization of a standard dataset."""
    ds = create_test_dataset()
    file_path = tmp_path / "test_dataset.pkl"

    ds.save(str(file_path))

    # Verification: Check if the file exists and can be read
    assert os.path.exists(file_path)
    
    saved_data = read_saved_dataset(str(file_path))
    
    # Basic assertion on the contents
    assert saved_data[0].shape == (3, 2) # _data
    assert saved_data[1].shape == (3,) # _targets
    assert saved_data[2] == np.float64 # _dtype

def test_save_handles_constant_features_per_samplet_failure(tmp_path):
    """Test that save fails if per-samplet checks are enabled and they fail."""
    
    # 1. Setup the mock to raise an exception when called
    def failing_check_per_samplet(data):
        raise ValueError("Constant values detected in a samplet!")
    
    ds = create_test_dataset(mock_check_behavior=(failing_check_per_samplet, lambda x: None))
    file_path = tmp_path / "test_dataset_fail_per.pkl"

    # 2. Attempt to save with the check enabled (default False)
    with pytest.raises(ValueError, match="Constant values detected in a samplet!"):
        ds.save(str(file_path), allow_constant_features=False)

    # 3. Verification: The file should not exist or should be incomplete
    assert not os.path.exists(file_path)

def test_save_bypass_constant_features_per_samplet(tmp_path):
    """Test that save proceeds even if the check would fail, when allowed."""
    
    # 1. Setup the mock to raise an exception when called
    def failing_check_per_samplet(data):
        raise ValueError("Constant values detected in a samplet!")
    
    ds = create_test_dataset(mock_check_behavior=(failing_check_per_samplet, lambda x: None))
    file_path = tmp_path / "test_dataset_bypass_per.pkl"

    # 2. Attempt to save by allowing the constant features
    # We expect this to succeed because the check is bypassed by the flag.
    ds.save(str(file_path), allow_constant_features=True)

    # 3. Verification: The file should exist
    assert os.path.exists(file_path)

def test_save_handles_constant_features_across_samplets_failure(tmp_path):
    """Test that save fails if across-samplet checks are enabled and they fail."""

    # 1. Setup the mock to raise an exception when called
    def failing_check_across_samplets(data_matrix):
        raise ConstantValuesException("Constant values detected across subjects!")
    
    ds = create_test_dataset(mock_check_behavior=(lambda x: None, failing_check_across_samplets))
    file_path = tmp_path / "test_dataset_fail_across.pkl"

    # 2. Attempt to save with the check enabled (default False)
    with pytest.raises(ConstantValuesException, match="Constant values detected across subjects!"):
        ds.save(str(file_path), allow_constant_features_across_samplets=False)

    # 3. Verification: The file should not exist
    assert not os.path.exists(file_path)

def test_save_bypass_constant_features_across_samplets(tmp_path):
    """Test that save proceeds even if the check would fail, when allowed."""

    # 1. Setup the mock to raise an exception when called
    def failing_check_across_samplets(data_matrix):
        raise ConstantValuesException("Constant values detected across subjects!")

    ds = create_test_dataset(mock_check_behavior=(lambda x: None, failing_check_across_samplets))
    file_path = tmp_path / "test_dataset_bypass_across.pkl"

    # 2. Attempt to save by allowing the constant features
    ds.save(str(file_path), allow_constant_features_across_samplets=True)

    # 3. Verification: The file should exist
    assert os.path.exists(file_path)

def test_save_io_error_handling(tmp_path):
    """Test that IOError is raised if file operation fails."""
    
    # Use a path that is known to be inaccessible or invalid for writing
    # This is highly OS dependent, but we can use a directory name instead of a file name
    inaccessible_path = tmp_path / "inaccessible_directory"
    
    ds = create_test_dataset()
    
    # We expect the open() call to fail with an IOError/PermissionError, 
    # which should be caught and re-raised as the specific format.
    
    # Note: Standard pytest setup often prevents true permission denial. 
    # We rely on the structure of the try/except block.
    with pytest.raises(IOError, match="Unable to save the dataset to file:"):
        # Forcing an IOError by trying to open a directory as a file
        ds.save(str(inaccessible_path), allow_constant_features=True, allow_constant_features_across_samplets=True)

def test_save_with_both_flags_bypass(tmp_path):
    """Test that saving succeeds when both constant feature checks are bypassed."""
    
    # Setup the mocks to fail
    def failing_check_per_samplet(data):
        raise ValueError("Should not be reached")
    def failing_check_across_samplets(data_matrix):
        raise ConstantValuesException("Should not be reached")
    
    ds = create_test_dataset(mock_check_behavior=(failing_check_per_samplet, failing_check_across_samplets))
    file_path = tmp_path / "test_dataset_both_bypass.pkl"

    # Both flags are True, so checks are skipped.
    ds.save(str(file_path), 
             allow_constant_features=True, 
             allow_constant_features_across_samplets=True)

    assert os.path.exists(file_path)

# Since the original code snippet did not provide definitions for ConstantValuesException 
# or InfiniteOrNaNValuesException, we define minimal versions here to prevent test failures.
class ConstantValuesException(Exception): pass
class InfiniteOrNaNValuesException(Exception): pass
