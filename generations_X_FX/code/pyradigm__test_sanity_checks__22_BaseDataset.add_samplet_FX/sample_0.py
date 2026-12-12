import pytest
import numpy as np
from unittest.mock import MagicMock, patch
from abc import ABC
from collections.abc import Iterable

# Assuming these imports are available in the project environment
# We must define a minimal structure to make BaseDataset concrete for testing
class MockBaseDataset(ABC):
    """A mock concrete implementation of BaseDataset for testing."""
    def __init__(self, target_type=float, dtype=float, allow_nan_inf=False, encode_nonnumeric=False):
        self._target_type = target_type
        self._dtype = dtype
        self._allow_nan_inf = allow_nan_inf
        self._data = {}
        self._targets = {}
        self._feature_names = None
        self._num_features = 0
        
    # Mock methods required by add_samplet
    def _check_id(self, samplet_id):
        return samplet_id
    
    def _check_features(self, features):
        # Minimal check: ensures features is iterable/array
        return features
    
    def _check_target(self, target):
        return target
    
    def _check_feature_names(self, feature_names, nfeats):
        # Minimal check: ensures feature names are valid
        return feature_names

    def add_attr(self, name, samplet_id, value):
        # Mock implementation of attribute addition
        pass

# Import the function under test using the structure provided
# Since we cannot import the actual pyradigm.base.py, we use our mock structure
from pyradigm.base import BaseDataset # Placeholder import, using MockBaseDataset for actual testing
BaseDataset = MockBaseDataset 


@pytest.fixture
def dataset():
    """Fixture providing a clean BaseDataset instance."""
    ds = BaseDataset()
    ds._num_features = 5
    return ds


# --- Test Cases for Successful Addition ---

def test_add_samplet_success_basic(dataset):
    """Test successful addition of a samplet without extra metadata."""
    samplet_id = "s1"
    features = np.random.rand(dataset._num_features)
    target = 1
    
    dataset.add_samplet(samplet_id, features, target)
    
    assert samplet_id in dataset._data
    assert dataset._data[samplet_id] == features
    assert dataset._targets[samplet_id] == target
    assert dataset._num_features == dataset._num_features # Check if internal state was maintained/set
    assert dataset._feature_names is None # Should remain None if not provided

def test_add_samplet_success_with_feature_names(dataset):
    """Test successful addition when feature names are provided for the first time."""
    samplet_id = "s1"
    features = np.random.rand(dataset._num_features)
    target = 0
    feature_names = ['f1', 'f2', 'f3', 'f4', 'f5']
    
    dataset.add_samplet(samplet_id, features, target, feature_names=feature_names)
    
    assert dataset._feature_names == feature_names
    assert dataset._data[samplet_id] is not None

def test_add_samplet_success_with_attributes_scalar(dataset):
    """Test successful addition when attributes are provided as a single value."""
    samplet_id = "s1"
    features = np.random.rand(dataset._num_features)
    target = 1
    attr_name = "group"
    attr_value = "A"
    
    # We mock add_attr to ensure it was called correctly
    with patch.object(dataset, 'add_attr') as mock_add_attr:
        dataset.add_samplet(samplet_id, features, target, attr_names=attr_name, attr_values=attr_value)
        mock_add_attr.assert_called_once_with(attr_name, samplet_id, attr_value)

def test_add_samplet_success_with_attributes_list(dataset):
    """Test successful addition when attributes are provided as lists."""
    samplet_id = "s1"
    features = np.random.rand(dataset._num_features)
    target = 1
    attr_names = ['g1', 'g2']
    attr_values = ['A', 'B']
    
    # We mock add_attr to ensure it was called correctly
    with patch.object(dataset, 'add_attr') as mock_add_attr:
        dataset.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)
        
        # Should be called twice, once for each name/value pair
        assert mock_add_attr.call_count == 2
        mock_add_attr.assert_any_call('g1', samplet_id, 'A')
        mock_add_attr.assert_any_call('g2', samplet_id, 'B')


# --- Test Cases for Failure/Error Handling ---

def test_add_samplet_raises_error_on_id_conflict(dataset):
    """Test that ValueError is raised if ID exists and overwrite is False (default)."""
    samplet_id = "s1"
    features = np.random.rand(dataset._num_features)
    target = 1
    
    # Add the samplet successfully first
    dataset.add_samplet(samplet_id, features, target)
    
    # Try adding it again without overwrite
    with pytest.raises(ValueError, match=f'{samplet_id} already exists in this dataset!'):
        dataset.add_samplet(samplet_id, features, target)

def test_add_samplet_success_on_id_conflict_with_overwrite(dataset):
    """Test that samplet is overwritten successfully when overwrite=True."""
    samplet_id = "s1"
    
    # Initial data
    features_old = np.random.rand(dataset._num_features)
    target_old = 1
    dataset.add_samplet(samplet_id, features_old, target_old)
    
    # New data
    features_new = np.random.rand(dataset._num_features)
    target_new = 0
    
    # Overwrite
    dataset.add_samplet(samplet_id, features_new, target_new, overwrite=True)
    
    # Check that the data was updated
    assert dataset._data[samplet_id] == features_new
    assert dataset._targets[samplet_id] == target_new

def test_add_samplet_raises_error_on_feature_name_mismatch(dataset):
    """Test that ValueError is raised if feature names conflict with existing ones."""
    # Set up existing feature names
    dataset._feature_names = ['a', 'b', 'c', 'd', 'e']
    
    samplet_id = "s1"
    features = np.random.rand(dataset._num_features)
    target = 1
    
    # Try adding with mismatched names
    with pytest.raises(ValueError):
        dataset.add_samplet(samplet_id, features, target, feature_names=['a', 'b', 'z', 'd', 'e'])

def test_add_samplet_raises_error_on_dimension_mismatch(dataset):
    """Test that ValueError is raised if the feature dimensionality changes."""
    
    # Set the existing dimension (5)
    dataset._num_features = 5
    
    samplet_id = "s1"
    # Create features with incorrect dimensionality (4 instead of 5)
    features_mismatch = np.random.rand(4) 
    target = 1
    
    # The function relies on internal checks (_check_features) and subsequent dimension comparisons.
    # Since _check_features is mocked, we need to ensure the flow hits the dimension check.
    # In the real implementation, the check happens via 'nfeats = features.size if isinstance(features, np.ndarray) else len(features)'
    # and comparison against `self._num_features` (if set).
    
    # Since we are testing the specific flow of add_samplet, we mock the checks to simulate the failure point
    with patch.object(dataset, '_check_features', side_effect=ValueError("Dimensionality mismatch")):
        with pytest.raises(ValueError, match="Dimensionality mismatch"):
             dataset.add_samplet(samplet_id, features_mismatch, target)


# --- Edge Case Tests ---

def test_add_samplet_handles_empty_features(dataset):
    """Test adding a samplet with empty features (should trigger EmptyFeatureSetException via _check_features)."""
    samplet_id = "s_empty"
    features = []
    target = 1
    
    # We rely on _check_features to raise the necessary exception
    with patch.object(dataset, '_check_features', side_effect=EmptyFeatureSetException):
        with pytest.raises(EmptyFeatureSetException):
            dataset.add_samplet(samplet_id, features, target)

def test_add_samplet_handles_none_feature_names(dataset):
    """Test that the samplet is added successfully when feature_names is None."""
    samplet_id = "s_none_names"
    features = np.random.rand(dataset._num_features)
    target = 1
    
    # Should succeed without error
    dataset.add_samplet(samplet_id, features, target, feature_names=None)
    assert samplet_id in dataset._data
