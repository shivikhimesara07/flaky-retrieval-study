import os
import pickle
import numpy as np
import pytest
import tempfile
from abc import ABC
from pyradigm.base import BaseDataset, ConstantValuesException
from unittest.mock import patch, MagicMock

# Define a minimal concrete class inheriting BaseDataset for testing purposes
class MockDataset(BaseDataset):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Mock required attributes for sanity checks
        self._data = None
        self._targets = None
        self._num_features = 10
        self.num_samplets = 2
        self._feature_names = [f'feature_{i}' for i in range(10)]
        self._attr = {}
        self._attr_dtype = {}
        self._dataset_attr = {}

    def add_samplet(self, id, features, target):
        # Minimal mock implementation
        pass

    def del_samplet(self, id):
        pass

    def data_and_targets(self):
        # Minimal mock implementation
        return self._data, self._targets, []

    def _check_for_constant_features_in_samplets(self, data):
        # Minimal mock implementation: Raise an exception if a specific condition is met
        # This allows us to test the logic path in save()
        if data is not None and np.allclose(data.mean(axis=0), 0.0):
             raise ConstantValuesException("In-samplet constant features detected.")

    def _check_for_constant_features_across_samplets(self, data_matrix):
        # Minimal mock implementation: Raise an exception if a specific condition is met
        # This allows us to test the logic path in save()
        if data_matrix is not None and np.allclose(data_matrix.mean(axis=0), 0.0):
            raise ConstantValuesException("Cross-samplet constant features detected.")

# --- Fixtures ---

@pytest.fixture
def setup_dataset():
    """Fixture to create a basic dataset instance."""
    ds = MockDataset()
    # Set up some mock data for internal checks to pass initially
    ds._data = np.random.rand(ds.num_features, ds.num_samplets)
    ds._targets = np.random.rand(ds.num_samplets)
    return ds

@pytest.fixture
def zero_data_dataset(setup_dataset):
    """Fixture for a dataset that triggers the in-samplet constant check."""
    ds = setup_dataset
    # Set data such that _check_for_constant_features_in_samplets would trigger
    ds._data = np.zeros((ds.num_features, ds.num_samplets))
    return ds

@pytest.fixture
def cross_constant_data_dataset(setup_dataset):
    """Fixture for a dataset that triggers the cross-samplet constant check."""
    ds = setup_dataset
    # Set data such that _check_for_constant_features_across_samplets would trigger
    # (Note: In a real scenario, the check would run on the data matrix)
    ds._data = np.zeros((ds.num_features, ds.num_samplets))
    return ds


# --- Tests ---

def test_save_successful(setup_dataset):
    """Test that save completes successfully when no checks fail."""
    temp_file = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False)
    file_path = temp_file.name
    
    try:
        setup_dataset.save(file_path)
        
        # Verification (optional but good practice): check if the file exists
        assert os.path.exists(file_path)
        
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


def test_save_io_error(setup_dataset):
    """Test that IOError is raised if file writing fails."""
    # Use a path that is guaranteed to be invalid or inaccessible (e.g., root directory on a system where permission is restricted, or a non-existent mount point)
    # Using a temporary file name but patching open() to simulate failure is more reliable.
    
    # Mock open() to raise an IOError
    with patch('builtins.open', MagicMock()) as mock_open:
        mock_open.side_effect = IOError("Permission denied")
        
        with pytest.raises(IOError) as excinfo:
            setup_dataset.save("/path/to/unwritable/file.pkl")
        
        assert "Unable to save the dataset to file" in str(excinfo.value)


def test_save_constant_features_in_samplet_check(zero_data_dataset):
    """
    Test that save raises ConstantValuesException when the data is constant
    per samplet, and allow_constant_features is False.
    """
    temp_file = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False)
    file_path = temp_file.name

    try:
        with pytest.raises(ConstantValuesException):
            # The zero_data_dataset is set up to trigger the internal check
            zero_data_dataset.save(file_path)
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


def test_save_constant_features_in_samplet_check_is_bypassed(zero_data_dataset):
    """
    Test that save succeeds when the data is constant per samplet,
    but allow_constant_features is True.
    """
    temp_file = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False)
    file_path = temp_file.name

    try:
        # Setting the flag to True should prevent the check from raising an exception
        zero_data_dataset.save(file_path, allow_constant_features=True)
        assert os.path.exists(file_path)
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


def test_save_constant_features_across_samplets_check(cross_constant_data_dataset):
    """
    Test that save raises ConstantValuesException when features are constant
    across all samplets, and allow_constant_features_across_samplets is False.
    """
    temp_file = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False)
    file_path = temp_file.name

    try:
        with pytest.raises(ConstantValuesException):
            # The cross_constant_data_dataset is set up to trigger the internal check
            cross_constant_data_dataset.save(
                file_path, allow_constant_features_across_samplets=False
            )
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


def test_save_constant_features_across_samplets_check_is_bypassed(cross_constant_data_dataset):
    """
    Test that save succeeds when features are constant across samplets,
    but allow_constant_features_across_samplets is True.
    """
    temp_file = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False)
    file_path = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False).name

    try:
        # Setting the flag to True should prevent the check from raising an exception
        cross_constant_data_dataset.save(
            file_path, allow_constant_features_across_samplets=True
        )
        assert os.path.exists(file_path)
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


# Test case for generic exception propagation (e.g., if pickle itself fails unexpectedly)
def test_save_generic_exception_propagation(setup_dataset):
    """Test that a non-IOError exception is re-raised."""
    temp_file = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False)
    file_path = temp_file.name

    # Mock open() to raise a generic Runtime Error
    with patch('builtins.open', MagicMock()) as mock_open:
        mock_open.side_effect = RuntimeError("Internal serialization failure")
        
        # Ensure that the generic exception is re-raised, not wrapped in IOError
        with pytest.raises(RuntimeError):
            setup_dataset.save(file_path)
    
    if os.path.exists(file_path):
        os.remove(file_path)
