import os
import pickle
import numpy as np
from abc import ABC
from unittest import mock
from pyradigm.base import BaseDataset

# --- Mock Subclass for Testing ---
# Since BaseDataset is an ABC, we need a concrete implementation 
# that provides the required internal state for testing.
class MockDataset(BaseDataset):
    """A mock dataset to allow testing the save method logic."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize necessary attributes that the real BaseDataset 
        # would set during initialization/data loading.
        self._data = np.zeros((10, 3))
        self._targets = np.zeros(10)
        self._num_features = 3
        self.num_samplets = 10
        self._feature_names = ['f1', 'f2', 'f3']
        self._attr = {}
        self._attr_dtype = None
        self._dataset_attr = {}

    def data_and_targets(self):
        # Mock implementation for data retrieval
        return self._data, self._targets, [1, 2]

    # Mock implementations of the internal checks, as their actual logic 
    # is complex and outside the scope of testing `save`.
    def _check_for_constant_features_in_samplets(self, data):
        # This method should raise an exception if constant features are found
        raise ValueError("Mock: Constant features found per samplet!")

    def _check_for_constant_features_across_samplets(self, data_matrix):
        # This method should raise an exception if constant features are found
        raise ValueError("Mock: Constant features found across samples!")

# --- Pytest Fixtures and Tests ---

def test_save_success_happy_path(tmp_path):
    """Test that save succeeds when no constant feature checks fail."""
    ds = MockDataset()
    file_path = tmp_path / "test_dataset.pkl"

    # We use the real methods here, assuming they pass in this simple mock
    # (i.e., they do not raise the exceptions defined above).
    # Since the mock is designed to raise them, we must temporarily bypass them
    # by patching them to ensure success.
    with mock.patch.object(ds, '_check_for_constant_features_in_samplets', autospec=True) as mock_in_check, \
         mock.patch.object(ds, '_check_for_constant_features_across_samplets', autospec=True) as mock_across_check:
        
        ds.save(str(file_path))

    # Verify the internal checks were called
    mock_in_check.assert_called_once()
    mock_across_check.assert_called_once()

    # Verify the file was created
    assert os.path.exists(str(file_path))

    # Test read-back to ensure data integrity (basic check)
    with open(str(file_path), 'rb') as f:
        data, targets, _, _, _, _, _, _, _ = pickle.load(f)
    
    assert data.shape == (10, 3)
    assert len(targets) == 10


def test_save_success_with_checks_disabled(tmp_path):
    """Test save when both constant feature checks are disabled (True)."""
    ds = MockDataset()
    file_path = tmp_path / "test_disabled.pkl"

    # We must patch the checks so they are *not* called or raise exceptions
    with mock.patch.object(ds, '_check_for_constant_features_in_samplets', autospec=True) as mock_in_check, \
         mock.patch.object(ds, '_check_for_constant_features_across_samplets', autospec=True) as mock_across_check:
        
        # Set flags to True
        ds.save(str(file_path), 
                 allow_constant_features=True, 
                 allow_constant_features_across_samplets=True)
    
    # The checks should NOT have been called if the internal logic correctly short-circuited
    # (Note: In the actual BaseDataset implementation, the checks are called IF 
    # the flag is False. If the flag is True, the check is skipped, meaning the mock 
    # should not be called.)
    mock_in_check.assert_not_called()
    mock_across_check.assert_not_called()
    
    assert os.path.exists(str(file_path))


def test_save_raises_ioerror_on_disk_failure(tmp_path):
    """Test that save raises IOError if the file cannot be opened or written to."""
    ds = MockDataset()
    
    # Use a path that is known to be invalid or inaccessible
    # We use a directory path instead of a file path
    invalid_file_path = tmp_path / "directory_instead_of_file"

    # Patch open() to simulate a PermissionError which is a subclass of OSError
    with mock.patch('builtins.open', 
                        mock.mock_open()) as mock_open:
        
        # Simulate the IOError occurring during the 'wb' mode open
        # We need the mocked open to raise an error when called with 'wb'
        mock_open.side_effect = IOError("Simulated disk failure")

        with mock.raises(IOError, match=r"Unable to save the dataset to file"):
            ds.save(str(invalid_file_path))


@mock.patch.object(MockDataset, '_check_for_constant_features_in_samplets')
@mock.patch.object(MockDataset, '_check_for_constant_features_across_samplets')
def test_save_raises_on_constant_features_per_samplet(mock_across_check, mock_in_check, tmp_path):
    """Test that save raises an error if per-samplet constant features are found."""
    ds = MockDataset()
    file_path = tmp_path / "test_fail_samplet.pkl"

    # Setup the mock to raise the expected exception when called
    mock_in_check.side_effect = ValueError("Too constant!")

    with mock.raises(ValueError, match="Too constant!"):
        ds.save(str(file_path), allow_constant_features=False, allow_constant_features_across_samplets=True)

    # Ensure the relevant check was called
    mock_in_check.assert_called_once()
    # Ensure the other check was skipped
    mock_across_check.assert_not_called()


@mock.patch.object(MockDataset, '_check_for_constant_features_in_samplets')
@mock.patch.object(MockDataset, '_check_for_constant_features_across_samplets')
def test_save_raises_on_constant_features_across_samples(mock_in_check, mock_across_check, tmp_path):
    """Test that save raises an error if across-samplet constant features are found."""
    ds = MockDataset()
    file_path = tmp_path / "test_fail_across.pkl"

    # Setup the mock to raise the expected exception when called
    mock_across_check.side_effect = ValueError("Too constant!")

    # We must ensure the first check succeeds (i.e., does not raise) 
    # to reach the second check.
    mock_in_check.return_value = None

    with mock.raises(ValueError, match="Too constant!"):
        ds.save(str(file_path), allow_constant_features=True, allow_constant_features_across_samplets=False)

    # Ensure the relevant checks were called
    mock_in_check.assert_called_once()
    mock_across_check.assert_called_once()
