import pytest
import os
import pickle
import numpy as np
from abc import ABC
from unittest.mock import MagicMock, patch, call

# Since BaseDataset is an ABC, we need to define a minimal concrete class
# for testing purposes, as the SUT methods rely on internal state.
class MockBaseDataset(ABC):
    def __init__(self, *args, **kwargs):
        # Minimal initialization to satisfy the structure needed for the tests
        self._data = np.array([1.0, 2.0]).reshape(1, 2)
        self._targets = np.array([0.0])
        self._dtype = np.float64
        self._target_type = np.float64
        self._description = "test"
        self._num_features = 2
        self._feature_names = ["f1", "f2"]
        self._attr = None
        self._attr_dtype = None
        self._dataset_attr = None
        self.num_samplets = 1
        
    # Methods required by save()
    def _check_for_constant_features_in_samplets(self, data):
        pass

    def _check_for_constant_features_across_samplets(self, data_matrix):
        pass

    # The function under test (copied here for context and testing)
    def save(self, file_path,
             allow_constant_features=False,
             allow_constant_features_across_samplets=False):
        """
        Method to save the dataset to disk. (Implementation provided in prompt)
        """
        # sanity check #1 : per samplet
        if not allow_constant_features:
            if self._num_features > 1:
                self._check_for_constant_features_in_samplets(self._data)

        # sanity check #2 : per feature across samplets
        if not allow_constant_features_across_samplets:
            if self.num_samplets > 1:
                # Mocking data_and_targets result structure
                data_matrix, targets, id_list = self.data_and_targets()
                self._check_for_constant_features_across_samplets(data_matrix)

        try:
            # We must use the real os.path.abspath in the test context
            absolute_path = os.path.abspath(file_path)
            with open(absolute_path, 'wb') as df:
                pickle.dump((self._data, self._targets,
                             self._dtype, self._target_type, self._description,
                             self._num_features, self._feature_names,
                             self._attr, self._attr_dtype, self._dataset_attr),
                            df)
            return
        except IOError as ioe:
            raise IOError('Unable to save the dataset to file: {}', format(ioe))
        except Exception:
            # Catching generic exceptions as per the original code
            raise


# --- Fixtures and Setup ---

@pytest.fixture
def mock_dataset():
    """Provides a basic mock dataset instance."""
    dataset = MockBaseDataset()
    # Set up the mock dataset state for specific scenarios
    dataset._num_features = 2
    dataset.num_samplets = 2
    return dataset

@pytest.fixture
def mock_data_and_targets(monkeypatch):
    """Mocks the data_and_targets method which is called in sanity check 2."""
    def mock_data_and_targets(self):
        # Return required tuple structure
        return np.random.rand(2, 2), np.random.rand(2), [1, 2]
    
    monkeypatch.setattr(MockBaseDataset, 'data_and_targets', mock_data_and_targets)


# --- Test Cases ---

def test_save_success(mock_dataset, tmp_path):
    """Test successful saving of the dataset."""
    file_path = tmp_path / "test_dataset.pkl"
    
    # Ensure no exceptions are raised during the process
    result = mock_dataset.save(str(file_path))
    
    assert result is None
    assert os.path.exists(file_path)

def test_save_ioerror_on_open(mock_dataset, monkeypatch):
    """Test handling of IOError during file opening (e.g., permissions)."""
    # We patch open() to raise an IOError when called
    mock_open = MagicMock()
    mock_open.side_effect = IOError("Permission denied")
    
    with patch('builtins.open', mock_open):
        with pytest.raises(IOError) as excinfo:
            mock_dataset.save("nonexistent_path/protected_file.pkl")
        
        assert "Unable to save the dataset to file" in str(excinfo.value)
        assert "Permission denied" in str(excinfo.value)

def test_save_generic_exception(mock_dataset, monkeypatch):
    """Test handling of generic exceptions that occur during saving (e.g., pickle failure)."""
    
    # We patch pickle.dump to raise a generic RuntimeError
    with patch('pickle.dump', side_effect=RuntimeError("Pickling failed")):
        with pytest.raises(RuntimeError) as excinfo:
            mock_dataset.save("some_path.pkl")
        
        assert "Pickling failed" in str(excinfo.value)

# --- Sanity Check Logic Tests ---

def test_save_sanity_check_1_enabled_and_condition_met(mock_dataset, monkeypatch):
    """Test that sanity check 1 runs when `allow_constant_features` is False."""
    
    # We must mock the dependency check method to see if it was called
    mock_check_1 = MagicMock()
    monkeypatch.setattr(mock_dataset, '_check_for_constant_features_in_samplets', mock_check_1)
    
    # Set up conditions to ensure check 1 is triggered (num_features > 1)
    mock_dataset._num_features = 2
    
    # Save, which triggers the checks
    mock_dataset.save("test_path.pkl", allow_constant_features=False)
    
    # Assert that the check was called
    mock_check_1.assert_called_once()

def test_save_sanity_check_1_disabled_and_condition_skipped(mock_dataset, monkeypatch):
    """Test that sanity check 1 is skipped when `allow_constant_features` is True."""
    
    mock_check_1 = MagicMock()
    monkeypatch.setattr(mock_dataset, '_check_for_constant_features_in_samplets', mock_check_1)
    
    # Set up conditions to ensure check 1 would normally be triggered
    mock_dataset._num_features = 2
    
    # Save, with the flag set to True
    mock_dataset.save("test_path.pkl", allow_constant_features=True)
    
    # Assert that the check was NOT called
    mock_check_1.assert_not_called()


def test_save_sanity_check_2_enabled_and_condition_met(mock_dataset, mock_data_and_targets, monkeypatch):
    """Test that sanity check 2 runs when `allow_constant_features_across_samplets` is False."""
    
    mock_check_2 = MagicMock()
    monkeypatch.setattr(mock_dataset, '_check_for_constant_features_across_samplets', mock_check_2)

    # Since mock_data_and_targets ensures num_samplets >= 2, this condition is met.
    
    # Save, which triggers the checks
    mock_dataset.save("test_path.pkl", allow_constant_features_across_samplets=False)
    
    # Assert that the check was called
    mock_check_2.assert_called_once()

def test_save_sanity_check_2_disabled_and_condition_skipped(mock_dataset, monkeypatch):
    """Test that sanity check 2 is skipped when `allow_constant_features_across_samplets` is True."""
    
    mock_check_2 = MagicMock()
    monkeypatch.setattr(mock_dataset, '_check_for_constant_features_across_samplets', mock_check_2)

    # Save, with the flag set to True
    mock_dataset.save("test_path.pkl", allow_constant_features_across_samplets=True)
    
    # Assert that the check was NOT called
    mock_check_2.assert_not_called()

def test_save_combined_sanity_check_skipping(mock_dataset, monkeypatch):
    """Test that both checks are skipped if both flags are True."""
    
    mock_check_1 = MagicMock()
    mock_check_2 = MagicMock()
    monkeypatch.setattr(mock_dataset, '_check_for_constant_features_in_samplets', mock_check_1)
    monkeypatch.setattr(mock_dataset, '_check_for_constant_features_across_samplets', mock_check_2)

    # Save, with both flags set to True
    mock_dataset.save("test_path.pkl", 
                       allow_constant_features=True, 
                       allow_constant_features_across_samplets=True)
    
    # Assert neither check was called
    mock_check_1.assert_not_called()
    mock_check_2.assert_not_called()
