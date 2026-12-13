import numpy as np
import os
import pickle
import pytest
from unittest.mock import patch, MagicMock
from collections.abc import ABC

# Assuming these are the required imports based on the provided context
from pyradigm.base import BaseDataset 
# We need to mock the exceptions that the base class relies on
class ConstantValuesException(Exception):
    pass
class IOError(Exception):
    pass

# --- Setup Helper ---
@pytest.fixture
def mock_dataset():
    """Fixture to provide a minimal, mockable BaseDataset instance."""
    # We need to manually set some attributes that save() relies on
    ds = BaseDataset()
    ds._num_features = 2
    ds.num_samplets = 10
    ds._data = np.random.rand(10, 2)
    ds._targets = np.random.rand(10)
    ds._dtype = np.float64
    ds._target_type = np.dtype
    ds._description = 'test'
    ds._feature_names = ['f1', 'f2']
    ds._attr = {}
    ds._attr_dtype = np.float64
    ds._dataset_attr = {}
    return ds

# --- Tests ---

def test_save_successful_execution(mock_dataset, tmp_path):
    """Test that save executes without errors when conditions are met."""
    file_path = tmp_path / "test_success.pkl"

    # Ensure the internal checks do *not* raise exceptions during the test
    with patch.object(mock_dataset, '_check_for_constant_features_in_samplets') as mock_check_in:
        with patch.object(mock_dataset, '_check_for_constant_features_across_samplets') as mock_check_across:
            
            # The save method should complete successfully
            mock_dataset.save(file_path)
            
            # Verify that the internal checks were run if the flags allowed them
            mock_check_in.assert_not_called() # Since we mock the checks, we assume they pass by default unless configured
            mock_check_across.assert_not_called()

    # Check if the file was created
    assert os.path.exists(file_path)
    
    # Optional: Verify the saved data structure integrity (basic check)
    with open(file_path, 'rb') as f:
        data = pickle.load(f)
    assert len(data) > 0 # Check that something was actually pickled

def test_save_io_error_handling(mock_dataset):
    """Test that save raises IOError when file writing fails."""
    # We mock the open function to force an IOError
    with patch('builtins.open', MagicMock()) as mock_open:
        
        # Set the mock to raise an IOError during the 'with open' block
        mock_open.side_effect = IOError("Simulated disk failure")

        with pytest.raises(IOError) as excinfo:
            mock_dataset.save("nonexistent_path/fail.pkl")
        
        assert "Unable to save the dataset to file" in str(excinfo.value)


def test_constant_features_in_samplet_failure(mock_dataset):
    """Test that save raises ConstantValuesException when a single samplet is constant
    and the flag is set to False."""
    
    # We need to mock the internal checks to simulate the failure path
    with patch.object(mock_dataset, '_check_for_constant_features_in_samplets') as mock_check_in:
        
        # Configure the mock to raise the expected exception
        mock_check_in.side_effect = ConstantValuesException("Constant samplet detected")

        with pytest.raises(ConstantValuesException):
            mock_dataset.save("test.pkl", allow_constant_features=False)
        
        mock_check_in.assert_called()


def test_constant_features_in_samplet_allowed(mock_dataset):
    """Test that save succeeds when a single samplet is constant
    but the flag is set to True."""
    
    # We need to mock the internal checks to simulate the success path (no exception)
    with patch.object(mock_dataset, '_check_for_constant_features_in_samplets') as mock_check_in:
        # Ensure the mock does not raise an exception
        mock_check_in.side_effect = None 
        
        try:
            mock_dataset.save("test_success.pkl", allow_constant_features=True)
        except ConstantValuesException:
            pytest.fail("ConstantValuesException should not have been raised.")
        
        mock_check_in.assert_called()


def test_constant_features_across_samplets_failure(mock_dataset):
    """Test that save raises ConstantValuesException when a feature is constant 
    across all samplets and the flag is set to False."""
    
    # We need to mock the internal checks to simulate the failure path
    with patch.object(mock_dataset, '_check_for_constant_features_across_samplets') as mock_check_across:
        
        # Configure the mock to raise the expected exception
        mock_check_across.side_effect = ConstantValuesException("Constant feature across subjects detected")

        with pytest.raises(ConstantValuesException):
            mock_dataset.save("test.pkl", allow_constant_features_across_samplets=False)
        
        mock_check_across.assert_called()


def test_constant_features_across_samplets_allowed(mock_dataset):
    """Test that save succeeds when a feature is constant 
    across all samplets but the flag is set to True."""

    # We need to mock the internal checks to simulate the success path (no exception)
    with patch.object(mock_dataset, '_check_for_constant_features_across_samplets') as mock_check_across:
        # Ensure the mock does not raise an exception
        mock_check_across.side_effect = None 

        try:
            mock_dataset.save("test_success.pkl", allow_constant_features_across_samplets=True)
        except ConstantValuesException:
            pytest.fail("ConstantValuesException should not have been raised.")
        
        mock_check_across.assert_called()

def test_save_with_mixed_flags(mock_dataset):
    """Test that checks related to the flag that is False are executed,
    and checks related to the flag that is True might or might not be executed
    (depending on the internal implementation logic, but should not crash)."""
    
    # Scenario: Per samplet check is False (should raise), Across samples check is True (should pass)
    
    # Setup mocks: In-sample check fails, Across-sample check passes
    with patch.object(mock_dataset, '_check_for_constant_features_in_samplets') as mock_check_in:
        mock_check_in.side_effect = ConstantValuesException("Failure in samples")
        
        with patch.object(mock_dataset, '_check_for_constant_features_across_samplets') as mock_check_across:
            mock_check_across.side_effect = None # This check passes

            with pytest.raises(ConstantValuesException):
                # Only the in-sample check should trigger the exception
                mock_dataset.save("test.pkl", 
                                 allow_constant_features=False, 
                                 allow_constant_features_across_samplets=True)
            
            mock_check_in.assert_called()
            mock_check_across.assert_not_called() # Should be skipped because the logic assumes it's safe if the previous check failed
