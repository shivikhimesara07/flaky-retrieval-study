from inspect import signature
from collections.abc import Iterable
import numpy as np
from pytest import raises
import pytest

# Assuming ClassificationDataset is available and inherits BaseDataset
from pyradigm.base import BaseDataset, ClassificationDataset
from pyradigm.utils import is_iterable_but_not_str

@pytest.fixture
def dataset():
    """Fixture to provide a fresh ClassificationDataset instance."""
    # Use ClassificationDataset as a concrete implementation of BaseDataset
    return ClassificationDataset(target_type=int, dtype=np.float64)


# --- Success Path Tests ---

def test_add_samplet_basic_success(dataset):
    """Tests successful addition of a samplet with features and target."""
    samplet_id = 'sample1'
    features = np.array([1.0, 2.0])
    target = 1
    
    dataset.add_samplet(samplet_id, features, target)
    
    # Assertions on internal state
    assert samplet_id in dataset._data
    assert dataset._data[samplet_id].tolist() == [1.0, 2.0]
    assert dataset._targets[samplet_id] == 1
    assert dataset._num_features == 2
    assert dataset._feature_names is None # Feature names are None initially

def test_add_samplet_with_feature_names(dataset):
    """Tests successful addition of a samplet when feature names are provided."""
    samplet_id = 'sample2'
    features = np.array([3.0, 4.0])
    target = 0
    feature_names = ['F1', 'F2']
    
    dataset.add_samplet(samplet_id, features, target, feature_names=feature_names)
    
    assert dataset._feature_names == feature_names
    assert dataset._num_features == 2

def test_add_samplet_overwrite_success(dataset):
    """Tests successful overwrite of an existing samplet."""
    samplet_id = 'overwrite_id'
    
    # First addition
    dataset.add_samplet(samplet_id, np.array([1.0]), 1)
    
    # Second addition (overwrite)
    new_features = np.array([99.0])
    new_target = 0
    dataset.add_samplet(samplet_id, new_features, new_target, overwrite=True)
    
    # Assert that the new values were stored
    assert dataset._targets[samplet_id] == 0
    assert dataset._data[samplet_id].tolist() == [99.0]

# --- Failure Path Tests (ValueErrors) ---

def test_add_samplet_id_conflict_without_overwrite(dataset):
    """Tests ValueError when adding an ID that already exists and overwrite=False (default)."""
    dataset.add_samplet('conflict_id', np.array([1]), 1)
    
    with raises(ValueError) as excinfo:
        dataset.add_samplet('conflict_id', np.array([2]), 0)
    
    assert "already exists" in str(excinfo.value)

def test_add_samplet_feature_dimensionality_mismatch(dataset):
    """Tests ValueError if the feature size does not match existing dataset dimensions."""
    
    # 1. Add a samplet to establish the feature dimensionality (e.g., 2 features)
    dataset.add_samplet('seed', np.array([1.0, 2.0]), 1)
    
    # 2. Try to add a samplet with a mismatching feature size (1 feature)
    with raises(ValueError) as excinfo:
        dataset.add_samplet('mismatch', np.array([3.0]), 0)
    
    assert "dimensionality of the current samplet does not match the current" in str(excinfo.value)

def test_add_samplet_feature_names_mismatch(dataset):
    """Tests ValueError if provided feature names do not match the feature size."""
    
    # 1. Add a samplet to establish the feature dimensionality (e.g., 2 features)
    dataset.add_samplet('seed', np.array([1.0, 2.0]), 1)
    
    # 2. Try to add a samplet with feature names that are too short
    short_names = ['F1'] 
    with raises(ValueError) as excinfo:
        dataset.add_samplet('mismatch_names', np.array([3.0, 4.0]), 0, feature_names=short_names)
    
    assert "do not match existing names" in str(excinfo.value)

# --- Attribute Handling Tests ---

def test_add_samplet_single_attribute(dataset):
    """Tests successful addition when providing a single attribute (string name)."""
    samplet_id = 'attr_single'
    features = np.array([1.0])
    target = 1
    attr_name = 'city'
    attr_value = 'NY'
    
    dataset.add_samplet(samplet_id, features, target, attr_names=attr_name, attr_values=attr_value)
    
    # Assuming add_attr works correctly and stores the attribute
    assert 'city' in dataset._attributes[samplet_id]
    assert dataset._attributes[samplet_id]['city'] == 'NY'

def test_add_samplet_list_of_attributes_success(dataset):
    """Tests successful addition when providing multiple attributes as lists."""
    samplet_id = 'attr_multi'
    features = np.array([1.0])
    target = 1
    
    attr_names = ['city', 'age']
    attr_values = ['NY', 30]
    
    dataset.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)
    
    assert 'city' in dataset._attributes[samplet_id]
    assert 'age' in dataset._attributes[samplet_id]
    assert dataset._attributes[samplet_id]['city'] == 'NY'
    assert dataset._attributes[samplet_id]['age'] == 30

def test_add_samplet_list_attribute_length_mismatch(dataset):
    """Tests ValueError when list of attr_names and attr_values have different lengths."""
    samplet_id = 'attr_mismatch'
    features = np.array([1.0])
    target = 1
    
    attr_names = ['city', 'age']
    attr_values = ['NY'] # Only one value provided
    
    with raises(ValueError) as excinfo:
        dataset.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)
        
    assert "must be a list of same length" in str(excinfo.value)

# --- Target Type Tests ---

def test_add_samplet_target_type_mismatch(dataset):
    """
    Tests TypeError if the target type changes (assuming internal checks exist).
    
    Note: Since the full implementation of _check_target is not provided, 
    this test assumes that the dataset initialization sets a strict target type
    and that the method enforces consistency.
    """
    # Dataset is initialized for int targets
    dataset.add_samplet('sample1', np.array([1]), 1) 
    
    # Attempting to add a float target (if the dataset is strict about type)
    with raises(TypeError) as excinfo:
        # Assuming the internal check fails when 2.0 (float) is passed 
        # when the dataset expects int targets.
        dataset.add_samplet('sample2', np.array([2]), 2.0) 
        
    assert "samplet to be added is of different data type" in str(excinfo.value)

# --- Complex/Edge Case Tests (Feature Types) ---

def test_add_samplet_features_as_list(dataset):
    """Tests that features can be passed as a list rather than an ndarray."""
    samplet_id = 'list_features'
    features = [1.0, 2.0] # Passed as a list
    target = 1
    
    dataset.add_samplet(samplet_id, features, target)
    
    # Check if the internal storage handled the list correctly (it should convert/store it)
    assert samplet_id in dataset._data
    # Since features is stored, we check its type/content
    assert dataset._data[samplet_id] == [1.0, 2.0]
    assert dataset._num_features == 2
