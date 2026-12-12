import numpy as np
import os
import pickle
import tempfile
from unittest.mock import patch, MagicMock
from pytest import raises, given, fixture

# Import the class under test
from pyradigm.base import BaseDataset
from pyradigm.base import ConstantValuesException

# --- Fixtures and Setup ---

@fixture
def simple_dataset():
    """Provides a minimal, valid BaseDataset instance."""
    # We need a concrete dataset to test saving, so we mock the internal
    # checks to ensure the save process proceeds without raising exceptions
    # due to constant values during setup.
    ds = BaseDataset(target_type=float, dtype=np.float64)
    
    # Manually set internal state required for save/checks
    ds._data = np.random.rand(10, 5)
    ds._targets = np.random.rand(10)
    ds._dtype = np.float64
    ds._target_type = float
    ds._description = "Test"
    ds._num_features = 5
    ds._feature_names = [f'f{i}' for i in range(5)]
    ds._attr = {}
    ds._attr_dtype = {}
    ds._dataset_attr = {}
    ds.num_samplets = 10
    
    # Mock the internal checking methods to prevent them from failing during setup
    # We must ensure these methods exist before mocking them
    ds._check_for_constant_features_in_samplets = MagicMock()
    ds._check_for_constant_features_across_samplets = MagicMock()
    
    return ds


@fixture
def dataset_with_constant_features_setup(simple_dataset):
    """
    Provides a dataset configured to fail the sanity check (per samplet).
    We achieve this by patching the internal check method to raise the exception.
    """
    # Patch the method to raise the exception immediately
    with patch.object(simple_dataset, '_check_for_constant_features_in_samplets', 
                      side_effect=ConstantValuesException("Test constant feature failure")):
        yield simple_dataset


@fixture
def dataset_with_constant_features_across_samplets_setup(simple_dataset):
    """
    Provides a dataset configured to fail the sanity check (across samplets).
    """
    # Patch the method to raise the exception immediately
    with patch.object(simple_dataset, '_check_for_constant_features_across_samplets', 
                      side_effect=ConstantValuesException("Test constant feature failure across samples")):
        yield simple_dataset

# --- Tests ---

def test_save_successful(simple_dataset, tmp_path):
    """
    Test that the dataset saves successfully to disk when checks are bypassed
    and no errors occur.
    """
    file_path = tmp_path / "test_ds.pkl"

    # Ensure checks are mocked to pass (default simple_dataset handles this)
    
    # Save the dataset
    simple_dataset.save(str(file_path))

    # Verify the file exists
    assert file_path.exists()

    # Optional: Verify content integrity by loading the pickle file
    with open(file_path, 'rb') as f:
        data, targets, dtype, target_type, description, num_features, feature_names, attr, attr_dtype, dataset_attr = pickle.load(f)

    assert data is simple_dataset._data
    assert num_features == simple_dataset._num_features
    assert description == simple_dataset._description


def test_save_raises_ioerror_on_failure(simple_dataset, tmp_path):
    """
    Test that IOError is raised if disk writing fails.
    """
    # Use a path that is guaranteed to fail (e.g., read-only root path)
    # Since we are in a test environment, we simulate the IOError during open/write.
    
    # Patch the built-in open function to raise IOError
    with patch('builtins.open', side_effect=IOError("Permission denied")):
        with raises(IOError) as excinfo:
            simple_dataset.save("/nonexistent/path/that/will/fail.pkl")
        
        assert "Unable to save the dataset to file" in str(excinfo.value)


def test_save_performs_sanity_check_per_samplet_by_default(simple_dataset_with_constant_features_setup, tmp_path):
    """
    Test that the per-samplet constant check runs when allow_constant_features=False.
    """
    file_path = tmp_path / "test_ds.pkl"
    
    # When the check is set up to fail, calling save should raise ConstantValuesException
    with raises(ConstantValuesException):
        simple_dataset_with_constant_features_setup.save(str(file_path))


def test_save_skips_sanity_check_per_samplet_when_allowed(simple_dataset_with_constant_features_setup, tmp_path):
    """
    Test that the per-samplet check is skipped when allow_constant_features=True.
    """
    file_path = tmp_path / "test_ds.pkl"
    
    # We expect the save to succeed even though the internal check is mocked to raise
    # if the flag allows it.
    simple_dataset_with_constant_features_setup.save(str(file_path), allow_constant_features=True)
    
    assert file_path.exists()


def test_save_performs_sanity_check_across_samplets_by_default(simple_dataset_with_constant_features_across_samplets_setup, tmp_path):
    """
    Test that the across-samplet constant check runs when allow_constant_features_across_samplets=False.
    """
    file_path = tmp_path / "test_ds.pkl"
    
    # When the check is set up to fail, calling save should raise ConstantValuesException
    with raises(ConstantValuesException):
        simple_dataset_with_constant_features_across_samplets_setup.save(str(file_path))


def test_save_skips_sanity_check_across_samplets_when_allowed(simple_dataset_with_constant_features_across_samplets_setup, tmp_path):
    """
    Test that the across-samplet check is skipped when allow_constant_features_across_samplets=True.
    """
    file_path = tmp_path / "test_ds.pkl"
    
    # We expect the save to succeed even though the internal check is mocked to raise
    # if the flag allows it.
    simple_dataset_with_constant_features_across_samplets_setup.save(
        str(file_path), 
        allow_constant_features_across_samplets=True
    )
    
    assert file_path.exists()

def test_save_passes_when_all_flags_are_allowed(simple_dataset, tmp_path):
    """
    Test that saving succeeds when both constant feature flags are set to True.
    """
    file_path = tmp_path / "test_ds.pkl"
    
    # We use the standard dataset (where checks pass by default)
    # but we explicitly pass True for both flags.
    simple_dataset.save(str(file_path), 
                         allow_constant_features=True, 
                         allow_constant_features_across_samplets=True)
    
    assert file_path.exists()
