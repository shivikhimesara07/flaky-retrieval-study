from abc import ABC
from pyradigm.base import BaseDataset, is_iterable_but_not_str
from pyradigm.base import PyradigmException
import pytest
import numpy as np

# Helper class to inherit from BaseDataset for testing purposes
class TestDataset(BaseDataset):
    """A simple derived class for testing BaseDataset methods."""
    pass

@pytest.fixture
def dataset():
    """Fixture providing a fresh BaseDataset instance."""
    # Initialize with default types
    ds = TestDataset(target_type=lambda x: x, dtype=np.float64)
    return ds

@pytest.fixture
def populated_dataset(dataset):
    """Fixture providing a dataset with one samplet already added."""
    ds = dataset
    # Add a baseline samplet (2 features)
    ds.add_samplet('sample_a', np.array([1.0, 2.0]), 1, feature_names=['f1', 'f2'])
    return ds

# --- Basic Functionality Tests ---

def test_add_samplet_success_minimal(dataset):
    """Tests successful addition of a samplet with minimum required arguments."""
    features = np.array([3.0, 4.0])
    target = 0
    
    dataset.add_samplet('sample_b', features, target)
    
    assert 'sample_b' in dataset._data
    assert dataset._data['sample_b'].tolist() == [3.0, 4.0]
    assert dataset._targets['sample_b'] == target
    assert dataset._num_features == 2

def test_add_samplet_success_with_feature_names(dataset):
    """Tests successful addition when feature names are provided."""
    features = np.array([5.0, 6.0])
    target = 1
    feature_names = ['feature_x', 'feature_y']
    
    dataset.add_samplet('sample_c', features, target, feature_names=feature_names)
    
    assert 'sample_c' in dataset._data
    assert dataset._feature_names == feature_names
    assert dataset._num_features == 2

def test_add_samplet_success_with_attributes_single(dataset):
    """Tests successful addition when a single attribute name and value are provided."""
    features = np.array([7.0])
    target = 0
    attr_name = 'source'
    attr_value = 'external'
    
    dataset.add_samplet('sample_d', features, target, attr_names=attr_name, attr_values=attr_value)
    
    # Check if the attribute was added via add_attr
    assert 'source' in dataset._attributes['sample_d']
    assert dataset._attributes['sample_d']['source'] == 'external'

def test_add_samplet_success_with_attributes_list(dataset):
    """Tests successful addition when attribute names and values are lists."""
    features = np.array([8.0, 9.0])
    target = 1
    attr_names = ['tag1', 'tag2']
    attr_values = ['A', 'B']
    
    dataset.add_samplet('sample_e', features, target, attr_names=attr_names, attr_values=attr_values)
    
    # Check if both attributes were added
    assert 'tag1' in dataset._attributes['sample_e']
    assert 'tag2' in dataset._attributes['sample_e']
    assert dataset._attributes['sample_e']['tag1'] == 'A'
    assert dataset._attributes['sample_e']['tag2'] == 'B'

def test_add_samplet_success_overwrite(populated_dataset):
    """Tests successful overwriting of an existing samplet."""
    # Sample A has features [1.0, 2.0]
    new_features = np.array([99.0, 99.0])
    new_target = 5
    
    # Overwrite sample_a
    populated_dataset.add_samplet('sample_a', new_features, new_target, overwrite=True)
    
    assert 'sample_a' in populated_dataset._data
    assert populated_dataset._data['sample_a'].tolist() == [99.0, 99.0]
    assert populated_dataset._targets['sample_a'] == new_target

# --- Failure/Validation Tests ---

def test_add_samplet_failure_id_collision(dataset):
    """Tests failure when adding a samplet with a duplicate ID and overwrite=False (default)."""
    dataset.add_samplet('dup_id', np.array([1.0]), 0)
    
    with pytest.raises(ValueError, match='dup_id already exists in this dataset!'):
        dataset.add_samplet('dup_id', np.array([2.0]), 1)

def test_add_samplet_failure_id_collision_no_overwrite(populated_dataset):
    """Tests failure when adding a samplet with a duplicate ID and overwrite=False."""
    # sample_a already exists
    with pytest.raises(ValueError, match='sample_a already exists in this dataset!'):
        populated_dataset.add_samplet('sample_a', np.array([1.0, 2.0]), 99)

def test_add_samplet_failure_dimensionality_mismatch(populated_dataset):
    """Tests failure when the feature size does not match the established dataset size."""
    # Populated dataset expects 2 features
    features_mismatch = np.array([10.0]) # Only 1 feature
    
    with pytest.raises(ValueError): # Expects a ValueError due to _check_features/dimensionality check
        populated_dataset.add_samplet('bad_dim', features_mismatch, 1)

def test_add_samplet_failure_feature_names_mismatch(populated_dataset):
    """Tests failure when feature names provided conflict with existing feature names."""
    # Populated dataset has feature names ['f1', 'f2']
    bad_feature_names = ['other_f1', 'f2'] # Changed name for f1
    
    with pytest.raises(ValueError): # Expects a ValueError due to _check_feature_names
        populated_dataset.add_samplet('sample_b', np.array([3.0, 4.0]), 1, feature_names=bad_feature_names)

def test_add_samplet_failure_attribute_list_length_mismatch(dataset):
    """Tests failure when attr_names list and attr_values list do not have the same length."""
    features = np.array([1.0])
    target = 0
    attr_names = ['name', 'age']
    attr_values = ['Alice'] # Length 1, names length 2
    
    with pytest.raises(ValueError, match='attr_values also must be a list of same length'):
        dataset.add_samplet('bad_attr', features, target, attr_names=attr_names, attr_values=attr_values)
