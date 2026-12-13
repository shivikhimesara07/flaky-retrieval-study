import numpy as np
import os
import shutil
import pickle
import tempfile
from abc import ABC
from unittest.mock import patch, MagicMock

# Import the class under test and required exceptions
from pyradigm.base import BaseDataset, ConstantValuesException, PyradigmException

# We need a concrete implementation of BaseDataset to test the methods
class MockBaseDataset(BaseDataset, ABC):
    """A concrete subclass used for testing BaseDataset methods."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize required attributes that are usually set by the dataset logic
        self._data = None
        self._targets = None
        self._num_features = 3
        self.num_samplets = 5
        self._feature_names = ['f1', 'f2', 'f3']
        self._attr = {}
        self._attr_dtype = None
        self._dataset_attr = {}

    # Mock the internal methods that save calls
    def _check_for_constant_features_in_samplets(self, data):
        """Mocks the per-samplet constant check."""
        # This mock assumes that if the data is intentionally constructed to be constant,
        # the exception is raised.
        if np.allclose(data, 0.0):
            raise ConstantValuesException("Samplet has constant features (all zeros).")

    def _check_for_constant_features_across_samplets(self, data_matrix):
        """Mocks the per-feature constant check."""
        # This mock assumes that if the data is intentionally constructed to be constant,
        # the exception is raised.
        if np.allclose(data_matrix, 1.0):
            raise ConstantValuesException("Feature is constant across all samples.")

    def data_and_targets(self):
        """Mocks the data retrieval method."""
        # Return dummy data structures
        data_matrix = np.random.rand(self.num_samplets, self._num_features)
        targets = np.random.rand(self.num_samplets)
        id_list = [f"s_{i}" for i in range(self.num_samplets)]
        return data_matrix, targets, id_list

    def __eq__(self, other):
        # Minimal implementation for test_save_load comparison logic (if needed)
        return True
    
    def __repr__(self):
        return "<MockBaseDataset>"


def test_save_success_no_checks_triggered():
    """Test that save completes successfully when no constant checks are triggered."""
    ds = MockBaseDataset()
    temp_file_path = os.path.join(tempfile.gettempdir(), "test_success.pkl")
    
    # Ensure the mock checks do not raise exceptions
    ds._data = np.random.rand(1, 3)
    
    # We expect no exceptions
    ds.save(temp_file_path, allow_constant_features=True, allow_constant_features_across_samplets=True)
    
    # Check if the file was created and is readable
    assert os.path.exists(temp_file_path)
    
    # Cleanup
    os.remove(temp_file_path)


def test_save_io_error_due_to_permissions():
    """Test that save raises IOError when disk writing fails."""
    ds = MockBaseDataset()
    # Use a path where writing is impossible (e.g., a read-only system directory)
    # Note: This test relies on OS permissions, which can be fragile.
    # We use a path structure that is likely to fail standard OS checks.
    
    # If running on Linux/macOS, '/root' or similar might work. 
    # We use a path that might exist but is restricted.
    bad_path = '/nonexistent_root/test_file.pkl' 

    with patch('builtins.open', MagicMock()) as mock_open:
        # Simulate the OS raising an IOError during the open/write phase
        mock_open.return_value.__enter__.side_effect = IOError("Permission denied")

        with pytest.raises(IOError) as excinfo:
            ds.save(bad_path)
        
        assert 'Unable to save the dataset to file' in str(excinfo.value)


def test_save_raises_constant_features_in_samplet():
    """Test that save raises ConstantValuesException when per-samplet check fails."""
    ds = MockBaseDataset()
    temp_file_path = os.path.join(tempfile.gettempdir(), "test_constant_samplet.pkl")

    # Set mock data that triggers the _check_for_constant_features_in_samplets mock
    ds._data = np.zeros((1, 3))
    
    # When allow_constant_features=False, the check should happen and raise
    with pytest.raises(ConstantValuesException) as excinfo:
        ds.save(temp_file_path, allow_constant_features=False, allow_constant_features_across_samplets=True)
    
    assert "Samplet has constant features" in str(excinfo.value)
    
    # Cleanup
    if os.path.exists(temp_file_path):
        os.remove(temp_file_path)


def test_save_raises_constant_features_across_samplets():
    """Test that save raises ConstantValuesException when per-feature check fails."""
    ds = MockBaseDataset()
    temp_file_path = os.path.join(tempfile.gettempdir(), "test_constant_feature.pkl")

    # Set mock data that triggers the _check_for_constant_features_across_samplets mock
    # Note: We only need to trigger the internal mock, the actual data contents are less important
    ds._data = np.ones((5, 3)) 

    # When allow_constant_features_across_samplets=False, the check should happen and raise
    with pytest.raises(ConstantValuesException) as excinfo:
        ds.save(temp_file_path, allow_constant_features=True, allow_constant_features_across_samplets=False)

    assert "Feature is constant across all samples" in str(excinfo.value)

    # Cleanup
    if os.path.exists(temp_file_path):
        os.remove(temp_file_path)


def test_save_bypass_constant_checks_successfully():
    """Test that if flags are set to True, checks are skipped and saving succeeds."""
    ds = MockBaseDataset()
    temp_file_path = os.path.join(tempfile.gettempdir(), "test_bypass_success.pkl")

    # Set data that *would* trigger the checks
    ds._data = np.zeros((1, 3))
    
    # By setting both flags to True, the checks are skipped, and the save should proceed
    try:
        ds.save(temp_file_path, allow_constant_features=True, allow_constant_features_across_samplets=True)
    except ConstantValuesException:
        assert False, "Should not raise ConstantValuesException when flags are True"
    
    assert os.path.exists(temp_file_path)

    # Cleanup
    os.remove(temp_file_path)
