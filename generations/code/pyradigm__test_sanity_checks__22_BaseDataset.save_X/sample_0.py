from abc import ABC
from typing import List, Tuple
import numpy as np
import os
import pickle
from pathlib import Path
from unittest.mock import MagicMock, patch

# Assuming BaseDataset and necessary exceptions are available in the project structure
# Since we are only testing 'save', we define a minimal stand-in for BaseDataset
# and necessary exceptions to make the test runnable.
# In a real project setup, these would be imported directly.

class ConstantValuesException(Exception):
    """Raised when constant feature values are detected."""
    pass

class BaseDataset(ABC):
    """Minimal stand-in for BaseDataset for testing save method."""
    def __init__(self,
                 target_type=float,
                 dtype=float,
                 allow_nan_inf=False,
                 encode_nonnumeric=False,
                 ):
        self._data = None
        self._targets = None
        self._dtype = np.float64
        self._target_type = target_type
        self._num_features = 0
        self.num_features = 0
        self._num_samplets = 0
        self.num_samplets = 0
        self._feature_names = []
        self._description = None
        self._attr = None
        self._attr_dtype = None
        self._dataset_attr = None

    def add_samplet(self, id_name: str, features: np.ndarray, target: float):
        # Mock implementation for testing
        self._num_samplets += 1
        self._num_features = features.shape[0]
        self._data = np.vstack([self._data if self._data is not None else [], features])
        self._targets = np.append(self._targets if self._targets is not None else [], target)

    def del_samplet(self, id_name: str):
        # Mock implementation for testing
        if self._num_samplets > 0:
            self._num_samplets -= 1
            self._data = self._data[0:self._num_samplets]
            self._targets = self._targets[0:self._num_samplets]

    def data_and_targets(self) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        # Mock implementation
        return self._data, self._targets, list(range(self._num_samplets))

    # Mocking the private check methods to allow testing the flow control
    # We will use patching to simulate these checks failing or succeeding.
    def _check_for_constant_features_in_samplets(self, data):
        pass

    def _check_for_constant_features_across_samplets(self, data_matrix):
        pass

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
            file_path = os.path.abspath(file_path)
            with open(file_path, 'wb') as df:
                pickle.dump((self._data, self._targets,
                             self._dtype, self._target_type, self._description,
                             self._num_features, self._feature_names,
                             self._attr, self._attr_dtype, self._dataset_attr),
                            df)
            return
        except IOError as ioe:
            raise IOError('Unable to save the dataset to file: {}', format(ioe))
        except Exception: # Catching generic exceptions for robustness in tests
            raise


def test_save_successful(tmp_path: Path):
    """Tests that saving a standard dataset succeeds."""
    ds = BaseDataset()
    ds._num_features = 3
    ds.num_features = 3
    ds._num_samplets = 2
    ds.num_samplets = 2
    ds._data = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    ds._targets = np.array([0.0, 1.0])

    file_path = tmp_path / "test_data.pkl"

    # Patch internal checks to ensure they pass silently
    with patch.object(ds, '_check_for_constant_features_in_samplets') as mock_check_samplets, \
         patch.object(ds, '_check_for_constant_features_across_samplets') as mock_check_features:

        ds.save(file_path)

        # Assert file exists
        assert os.path.exists(file_path)

        # Assert internal checks were called (since flags are False by default)
        mock_check_samplets.assert_called_once()
        mock_check_features.assert_called_once()

def test_save_io_error_handling(tmp_path: Path):
    """Tests that an IOError during saving is raised correctly."""
    ds = BaseDataset()
    ds._num_features = 3
    ds.num_features = 3
    ds._num_samplets = 2
    ds.num_samplets = 2
    ds._data = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    ds._targets = np.array([0.0, 1.0])

    file_path = tmp_path / "protected_data.pkl"

    # Mock open() to raise an IOError
    with patch('builtins.open', side_effect=IOError("Permission denied")):
        with raises(IOError) as excinfo:
            ds.save(file_path)

        assert 'Unable to save the dataset to file' in str(excinfo.value)

def test_save_passes_constant_features_samplet_check(tmp_path: Path):
    """Tests that saving succeeds when allow_constant_features is True, even if features are constant."""
    ds = BaseDataset()
    ds._num_features = 3
    ds.num_features = 3
    ds._num_samplets = 2
    ds.num_samplets = 2
    # All features in the first samplet are constant (all zeros)
    ds._data = np.array([[0.0, 0.0, 0.0], [1.0, 2.0, 3.0]])
    ds._targets = np.array([0.0, 1.0])

    file_path = tmp_path / "test_data_constant_samplet.pkl"

    # Patch the check method to simulate it raising an error if run
    with patch.object(ds, '_check_for_constant_features_in_samplets', side_effect=ConstantValuesException):
        # Test case 1: Flag is False (should fail)
        with raises(ConstantValuesException):
            ds.save(file_path, allow_constant_features=False)

        # Test case 2: Flag is True (should succeed)
        ds._data = np.array([[0.0, 0.0, 0.0], [1.0, 2.0, 3.0]]) # Reset data
        ds.save(file_path, allow_constant_features=True)
        assert os.path.exists(file_path)


def test_save_passes_constant_features_across_samplets_check(tmp_path: Path):
    """Tests that saving succeeds when allow_constant_features_across_samplets is True, even if features are constant across samplets."""
    ds = BaseDataset()
    ds._num_features = 3
    ds.num_features = 3
    ds._num_samplets = 3
    ds.num_samplets = 3
    # Feature 0 is constant (all ones) across all samplets
    ds._data = np.array([[1.0, 2.0, 3.0], [1.0, 5.0, 6.0], [1.0, 8.0, 9.0]])
    ds._targets = np.array([0.0, 1.0, 0.0])

    file_path = tmp_path / "test_data_constant_across_samplets.pkl"

    # Patch the check method to simulate it raising an error if run
    with patch.object(ds, '_check_for_constant_features_across_samplets', side_effect=ConstantValuesException):
        # Test case 1: Flag is False (should fail)
        with raises(ConstantValuesException):
            ds.save(file_path, allow_constant_features_across_samplets=False)

        # Test case 2: Flag is True (should succeed)
        ds._data = np.array([[1.0, 2.0, 3.0], [1.0, 5.0, 6.0], [1.0, 8.0, 9.0]]) # Reset data
        ds.save(file_path, allow_constant_features_across_samplets=True)
        assert os.path.exists(file_path)

def test_save_both_checks_bypass_success(tmp_path: Path):
    """Tests that saving succeeds when both flags are True, bypassing both sanity checks."""
    ds = BaseDataset()
    ds._num_features = 3
    ds.num_features = 3
    ds._num_samplets = 3
    ds.num_samplets = 3
    # Data is constant in both ways (per samplet and across samplets)
    ds._data = np.full((3, 3), 5.0)
    ds._targets = np.array([0.0, 1.0, 0.0])

    file_path = tmp_path / "test_data_both_bypass.pkl"

    # Patch both checks to simulate failure if run
    with patch.object(ds, '_check_for_constant_features_in_samplets', side_effect=ConstantValuesException), \
         patch.object(ds, '_check_for_constant_features_across_samplets', side_effect=ConstantValuesException):

        # Should succeed because both flags are True
        ds.save(file_path, allow_constant_features=True, allow_constant_features_across_samplets=True)
        assert os.path.exists(file_path)

def test_save_minimal_dataset_no_checks(tmp_path: Path):
    """Tests saving a dataset with only one samplet or one feature, where checks should be skipped."""
    ds = BaseDataset()
    ds._num_features = 1
    ds.num_features = 1
    ds._num_samplets = 1
    ds.num_samplets = 1
    ds._data = np.array([[1.0]])
    ds._targets = np.array([0.0])
    file_path = tmp_path / "test_minimal.pkl"

    # Patching to ensure checks are never called because N_features <= 1 or N_samplets <= 1
    with patch.object(ds, '_check_for_constant_features_in_samplets) as mock_check_samplets, \
         patch.object(ds, '_check_for_constant_features_across_samplets) as mock_check_features:

        ds.save(file_path)

        assert os.path.exists(file_path)
        # Assert checks were NOT called due to the size constraints
        mock_check_samplets.assert_not_called()
        mock_check_features.assert_not_called()

def test_save_non_io_exception_is_re_raised(tmp_path: Path):
    """Tests that non-IO exceptions raised during saving (e.g., pickle error) are re-raised."""
    ds = BaseDataset()
    ds._num_features = 3
    ds.num_features = 3
    ds._num_samplets = 2
    ds.num_samplets = 2
    ds._data = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    ds._targets = np.array([0.0, 1.0])

    file_path = tmp_path / "test_non_io.pkl"

    # Mock open() to raise a generic exception instead of IOError
    with patch('builtins.open', side_effect=ValueError("Serialization failed")):
        with raises(ValueError) as excinfo:
            ds.save(file_path)

        # Verify the original exception (ValueError) was re-raised
        assert str(excinfo.value) == "Serialization failed"
