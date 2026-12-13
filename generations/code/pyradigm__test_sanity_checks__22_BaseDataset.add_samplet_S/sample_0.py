import numpy as np
from unittest.mock import MagicMock
from pyradigm.base import BaseDataset
from pytest import raises
import random

# --- Helper Class for Testing ---
# Since we don't have the full implementation of BaseDataset, 
# we create a minimal subclass that allows us to mock/control internal state
class TestBaseDataset(BaseDataset):
    """A minimal subclass to control internal state for testing add_samplet."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize mock internal storage for features and targets
        self._data = {}
        self._targets = {}
        self._feature_names = None
        self._num_features = 0

    # Minimal implementation of required internal methods used by add_samplet
    def _check_id(self, samplet_id):
        # Simple ID check (assuming it just returns the ID if not already in _data)
        return samplet_id

    def _check_features(self, features):
        # Simple feature check (no strict dimension checking here, relies on add_samplet logic)
        return features

    def _check_target(self, target):
        # Simple target check
        return target

    def _check_feature_names(self, feature_names, nfeats):
        # Check if provided feature names match the expected number of features
        if feature_names is not None and len(feature_names) != nfeats:
            raise ValueError("Feature names count mismatch.")
        return feature_names

    def add_attr(self, name, samplet_id, value):
        # Mock implementation of attribute addition
        if isinstance(value, list) and len(value) != 1:
            raise ValueError("Mock error: Expected single value for single samplet.")
        # In a real scenario, this would store the attribute
        pass

# --- Test Cases ---

def test_add_samplet_success_basic():
    """Test successful addition of a single samplet with minimal required data."""
    ds = TestBaseDataset()
    samplet_id = "s1"
    features = np.array([1.0, 2.0, 3.0])
    target = 1
    
    ds.add_samplet(samplet_id, features, target)
    
    assert samplet_id in ds._data
    assert ds._data[samplet_id].shape == (3,)
    assert ds._targets[samplet_id] == target
    assert ds._num_features == 3

def test_add_samplet_success_with_feature_names():
    """Test successful addition where feature names are provided for the first samplet."""
    ds = TestBaseDataset()
    samplet_id = "s1"
    features = np.array([1.0, 2.0])
    target = 0
    feature_names = ["f1", "f2"]

    ds.add_samplet(samplet_id, features, target, feature_names=feature_names)

    assert ds._feature_names == feature_names
    assert ds._num_features == 2

def test_add_samplet_success_with_attributes_single():
    """Test successful addition with a single attribute value."""
    ds = TestBaseDataset()
    samplet_id = "s1"
    features = np.array([1.0])
    target = 0
    attr_name = "color"
    attr_value = "blue"

    ds.add_samplet(samplet_id, features, target, attr_names=attr_name, attr_values=attr_value)

    # Check that the attribute addition mechanism was triggered (via internal mock check)
    # We cannot assert the specific attribute storage without the full class, 
    # but we can assert the method completed without error.
    assert samplet_id in ds._data
    # (We rely on the minimal implementation of add_attr not raising an error here)


def test_add_samplet_success_with_attributes_list():
    """Test successful addition where attributes are provided as lists."""
    ds = TestBaseDataset()
    samplet_id = "s1"
    features = np.array([1.0])
    target = 0
    attr_names = ["a", "b"]
    attr_values = [10, 20]

    ds.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)

    # Check that the method completed successfully
    assert samplet_id in ds._data


def test_add_samplet_raises_error_duplicate_id_no_overwrite():
    """Test that adding a duplicate ID fails when overwrite=False (default)."""
    ds = TestBaseDataset()
    samplet_id = "s1"
    features = np.array([1.0])
    target = 0

    # Add the first samplet successfully
    ds.add_samplet(samplet_id, features, target)

    # Try to add the same ID again without overwrite
    with raises(ValueError, 's1 already exists in this dataset!'):
        ds.add_samplet(samplet_id, features, target)


def test_add_samplet_success_duplicate_id_with_overwrite():
    """Test that adding a duplicate ID succeeds when overwrite=True."""
    ds = TestBaseDataset()
    samplet_id = "s1"
    
    # 1. Add initial samplet
    ds.add_samplet(samplet_id, np.array([1.0]), 0)
    
    # 2. Add new features/target with overwrite=True
    new_features = np.array([99.0, 99.0])
    new_target = 1
    
    # This should succeed
    ds.add_samplet(samplet_id, new_features, new_target, overwrite=True)
    
    # Check if the state was updated (features and targets should reflect the overwrite)
    assert ds._targets[samplet_id] == 1
    assert ds._data[samplet_id].shape == (2,)


def test_add_samplet_raises_error_feature_names_mismatch():
    """Test that a ValueError is raised if provided feature names do not match feature dimensionality."""
    ds = TestBaseDataset()
    samplet_id = "s1"
    
    # Features have 3 elements
    features = np.array([1.0, 2.0, 3.0])
    target = 0
    
    # Feature names only have 2 elements
    bad_feature_names = ["f1", "f2"] 

    with raises(ValueError, 'Feature names count mismatch.'):
        ds.add_samplet(samplet_id, features, target, feature_names=bad_feature_names)


def test_add_samplet_raises_error_attribute_list_length_mismatch():
    """Test that a ValueError is raised if attr_names and attr_values are lists of unequal length."""
    ds = TestBaseDataset()
    samplet_id = "s1"
    features = np.array([1.0])
    target = 0
    
    attr_names = ["a", "b"]
    attr_values = [1] # Only one value

    with raises(ValueError, 'When you supply a list for attr_names, attr_values also must be a list of same length'):
        ds.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)

# Note: Testing feature dimensionality mismatch against *existing* data 
# (e.g., if ds._num_features was 5 and we pass 3) would require 
# modifying the internal state of the mock dataset to simulate the 
# pre-existing state, which is beyond the scope of a basic unit test 
# without the full implementation details. The current test focuses 
# on the explicit checks in `add_samplet`.
