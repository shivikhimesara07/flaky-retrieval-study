from abc import ABC
from typing import Any
from collections.abc import Iterable
import numpy as np
import pytest
from pyradigm.base import BaseDataset, is_iterable_but_not_str
from pyradigm.utils import PyradigmException, InvalidFeatureNamesException

# --- Mocking BaseDataset for testing ---
# Since we don't have the full implementation, we create a mock subclass
# to ensure the internal state variables exist and the logic paths can be hit.

class MockBaseDataset(BaseDataset):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._data = {}
        self._targets = {}
        self._feature_names = None
        self._num_features = 0

    # Mocking helper methods that are called by add_samplet
    def _check_id(self, samplet_id: str) -> str:
        # Simple mock: just returns the ID
        return samplet_id

    def _check_features(self, features: Any) -> Any:
        # Simple mock: just returns the features
        return features

    def _check_target(self, target: Any) -> Any:
        # Simple mock: just returns the target
        return target

    def _check_feature_names(self, feature_names: list, nfeats: int) -> list:
        # Mocking feature name validation (simplified)
        if feature_names is not None and len(feature_names) != nfeats:
            raise InvalidFeatureNamesException("Feature names mismatch dimensionality.")
        return feature_names

    def add_attr(self, name: Any, samplet_id: str, value: Any):
        """Mock attribute addition."""
        pass

# Alias the mock class for testing
BaseDatasetTest = MockBaseDataset

# --- Fixtures ---

@pytest.fixture
def dataset():
    """Provides a clean BaseDataset instance for each test."""
    # Initialize with default settings
    return BaseDatasetTest(target_type=float, dtype=np.float64)

@pytest.fixture
def sample_data():
    """Provides standard, valid sample data."""
    return {
        'features': np.array([1.0, 2.0, 3.0]),
        'target': 5,
        'id': 'sample_a',
        'names': ['f1', 'f2', 'f3'],
        'attrs': ('attr_name', 'attr_value')
    }

# ====================================================================
# TEST SUITE FOR add_samplet
# ====================================================================

def test_add_samplet_success_basic(dataset: BaseDatasetTest, sample_data: dict):
    """Tests successful addition of a samplet without extra attributes."""
    features = sample_data['features']
    target = sample_data['target']
    samplet_id = sample_data['id']

    dataset.add_samplet(samplet_id, features, target)

    assert samplet_id in dataset._data
    assert dataset._data[samplet_id].shape == (3,)
    assert samplet_id in dataset._targets
    assert dataset._targets[samplet_id] == target
    assert dataset._num_features == 3
    assert dataset._feature_names is None

def test_add_samplet_success_with_feature_names(dataset: BaseDatasetTest, sample_data: dict):
    """Tests successful addition when feature names are provided for the first samplet."""
    features = sample_data['features']
    target = sample_data['target']
    samplet_id = sample_data['id']
    names = sample_data['names']

    dataset.add_samplet(samplet_id, features, target, feature_names=names)

    assert dataset._feature_names == names
    assert dataset._data[samplet_id].shape == (3,)

def test_add_samplet_success_with_attributes_single_string(dataset: BaseDatasetTest, sample_data: dict):
    """Tests successful addition when attributes are provided as a single string name."""
    features = sample_data['features']
    target = sample_data['target']
    samplet_id = sample_data['id']
    attr_name = "attr_name"
    attr_value = 100

    # Note: The implementation calls self.add_attr, which is mocked here.
    # We primarily test that the method signature handles it correctly.
    dataset.add_samplet(samplet_id, features, target, attr_names=attr_name, attr_values=attr_value)
    
    # We only assert the core data was added, as attribute tracking is mocked
    assert samplet_id in dataset._data

def test_add_samplet_success_with_attributes_list_of_tuples(dataset: BaseDatasetTest, sample_data: dict):
    """Tests successful addition when attributes are provided as a list (e.g., list of tuples)."""
    features = sample_data['features']
    target = sample_data['target']
    samplet_id = sample_data['id']
    
    attr_names = ['attr1', 'attr2']
    attr_values = [1, 2]
    
    dataset.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)
    
    # Assert basic data was added
    assert samplet_id in dataset._data

def test_add_samplet_success_with_overwrite(dataset: BaseDatasetTest, sample_data: dict):
    """Tests successful addition when overwriting an existing samplet."""
    features_a = np.array([1.0, 1.0])
    features_b = np.array([9.0, 9.0])
    samplet_id = 'overwrite_test'

    # 1. Add initial samplet
    dataset.add_samplet(samplet_id, features_a, 10)
    assert dataset._data[samplet_id].sum() == 2.0

    # 2. Add second samplet with overwrite=True
    dataset.add_samplet(samplet_id, features_b, 20, overwrite=True)

    # Verify the features were updated
    assert dataset._data[samplet_id].sum() == 18.0
    assert dataset._targets[samplet_id] == 20

def test_add_samplet_raises_error_if_id_exists_and_no_overwrite(dataset: BaseDatasetTest, sample_data: dict):
    """Tests that adding a duplicate ID fails when overwrite=False (default)."""
    samplet_id = sample_data['id']
    
    # 1. Add initial samplet
    dataset.add_samplet(samplet_id, sample_data['features'], sample_data['target'])
    
    # 2. Attempt to add duplicate samplet without overwrite
    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet(samplet_id, sample_data['features'], 99)
    
    assert 'already exists in this dataset!' in str(excinfo.value)

# --- Feature Dimension Checks ---

def test_add_samplet_raises_invalid_feature_names_if_length_mismatch(dataset: BaseDatasetTest, sample_data: dict):
    """Tests that feature names must match the dimensionality of the features."""
    
    # Features has 3 dimensions
    features = sample_data['features']
    
    # Provide feature names of length 2
    invalid_names = ['f1', 'f2']

    with pytest.raises(InvalidFeatureNamesException) as excinfo:
        dataset.add_samplet(sample_data['id'], features, sample_data['target'], feature_names=invalid_names)

    assert 'Feature names mismatch dimensionality' in str(excinfo.value)

# --- Attribute Handling Checks ---

def test_add_samplet_raises_error_when_list_attr_names_and_mismatched_lengths(dataset: BaseDatasetTest, sample_data: dict):
    """Tests that attr_names and attr_values lists must have the same length."""
    features = sample_data['features']
    target = sample_data['target']
    samplet_id = sample_data['id']
    
    attr_names = ['attr1', 'attr2']
    # Mismatch length (only 1 value provided)
    attr_values = [1] 

    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)

    assert 'must be a list of same length' in str(excinfo.value)

def test_add_samplet_raises_error_when_list_attr_names_and_non_iterable_attr_values(dataset: BaseDatasetTest, sample_data: dict):
    """Tests that attr_values must be iterable if attr_names is a list."""
    features = sample_data['features']
    target = sample_data['target']
    samplet_id = sample_data['id']
    
    attr_names = ['attr1', 'attr2']
    # Non-iterable value provided
    attr_values = 100 

    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)

    assert 'must be a list of same length' in str(excinfo.value)


# --- Data Type and Integrity Checks (Simulated) ---
# These tests rely on the internal checks (_check_features, _check_target)
# which we mocked. We test the resulting error paths based on the docstring.

def test_add_samplet_raises_type_error_on_data_type_mismatch(dataset: BaseDatasetTest, sample_data: dict):
    """
    Tests that adding samplet of different data type compared to existing samplets raises TypeError.
    
    Note: Since we mock _check_target, we must simulate the failure path.
    We assume that if the target value is an unsupported type, _check_target raises TypeError.
    """
    # 1. Add a samplet (simulating success)
    dataset.add_samplet(sample_data['id'], sample_data['features'], sample_data['target'])
    
    # 2. Attempt to add a samplet with a different (unsupported) target type
    # We bypass the mock here and manually check if the error would be raised 
    # if the underlying check mechanism failed (which it should for incompatible types).
    
    # Since our mock does not enforce this, we rely on the implementation detail that 
    # if _check_target failed, it would raise TypeError.
    # For practical purposes, if _check_target is functional:
    with pytest.raises(TypeError):
         # We call the function, assuming _check_target would catch this
        dataset.add_samplet(
            'another_samplet', 
            sample_data['features'], 
            'string_target_incompatible', # Assuming 'str' is incompatible with the dataset's target_type
            overwrite=True
        )

def test_add_samplet_handles_non_ndarray_features(dataset: BaseDatasetTest, sample_data: dict):
    """Tests that features provided as a standard list are handled correctly."""
    
    features_list = [1.0, 2.0, 3.0]
    target = sample_data['target']
    samplet_id = sample_data['id']

    dataset.add_samplet(samplet_id, features_list, target)

    assert samplet_id in dataset._data
    # Verify internal size tracking works for lists
    assert dataset._num_features == 3
