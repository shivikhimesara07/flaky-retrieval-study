from abc import ABC
from typing import List, Any, Union
import numpy as np
import pytest
from collections.abc import Iterable

# --- Mocking necessary components from pyradigm ---
# Since BaseDataset is an ABC and its internal methods are not provided,
# we create a minimal concrete implementation for testing purposes.

class BaseDataset(ABC):
    def __init__(self,
                 target_type=float,
                 dtype=float,
                 allow_nan_inf=False,
                 encode_nonnumeric=False,
                 ):
        if not callable(target_type):
            raise TypeError('target type must be callable, to allow for conversion!')
        self._target_type = target_type
        # Simplified setup for testing
        self._data = {}
        self._targets = {}
        self._num_features = 0
        self._feature_names = None
        self._attributes = {} # {samplet_id: {attr_name: value}}

    def _check_id(self, samplet_id: str) -> str:
        # Simplified check_id implementation
        return str(samplet_id)

    def _check_features(self, features: Union[list, np.ndarray]) -> Union[list, np.ndarray]:
        # Simplified check_features implementation
        if isinstance(features, list):
            return np.array(features)
        return features

    def _check_target(self, target: Any) -> Any:
        # Simplified check_target implementation (assuming basic type check)
        return target

    def _check_feature_names(self, feature_names: List[str], nfeats: int) -> List[str]:
        # Simplified check_feature_names implementation
        if feature_names is not None and self._feature_names is not None and len(feature_names) != len(self._feature_names):
            raise InvalidFeatureNamesException("Feature names length mismatch")
        return feature_names

    def add_attr(self, name: Union[str, List[str]], samplet_id: str, value: Any):
        # Mock implementation of add_attr
        if isinstance(name, str):
            self._attributes.setdefault(samplet_id, {})[name] = value
        elif isinstance(name, list):
            for n, v in zip(name, value):
                self._attributes.setdefault(samplet_id, {})[n] = v

    def del_samplet(self, samplet_id):
        if samplet_id in self._data:
            del self._data[samplet_id]
            del self._targets[samplet_id]
            if samplet_id in self._attributes:
                del self._attributes[samplet_id]

    @property
    def num_features(self):
        return self._num_features

    def save(self, path):
        # Mock save method for tests that rely on it (e.g., ConstantValuesException)
        pass


# Define a concrete class for testing
class TestDataset(BaseDataset):
    pass

# Custom exceptions needed for testing
class InvalidFeatureNamesException(Exception): pass
class EmptyFeatureSetException(Exception): pass
class ConstantValuesException(Exception): pass
class InfiniteOrNaNValuesException(Exception): pass
class PyradigmException(Exception): pass

# --- Unit Tests ---

def test_add_samplet_success_basic():
    """Test successful addition of a single samplet."""
    ds = TestDataset()
    features = np.array([1.0, 2.0])
    target = 5

    ds.add_samplet('sample1', features, target)

    assert 'sample1' in ds._data
    assert ds._targets['sample1'] == 5
    assert ds.num_features == 2
    assert ds._feature_names is None

def test_add_samplet_success_with_feature_names():
    """Test successful addition when feature names are provided."""
    ds = TestDataset()
    features = np.array([1.0, 2.0])
    target = 5
    names = ['featA', 'featB']

    ds.add_samplet('sample1', features, target, feature_names=names)

    assert ds.num_features == 2
    assert ds._feature_names == names

def test_add_samplet_id_conflict_raises_error_default():
    """Test ValueError when adding a samplet with an existing ID and overwrite=False."""
    ds = TestDataset()
    ds.add_samplet('sample1', np.array([1.0]), 5)

    with pytest.raises(ValueError, match="'sample1' already exists in this dataset!"):
        ds.add_samplet('sample1', np.array([2.0]), 6)

def test_add_samplet_id_conflict_success_with_overwrite():
    """Test successful update when adding a samplet with an existing ID and overwrite=True."""
    ds = TestDataset()
    ds.add_samplet('sample1', np.array([1.0]), 5)
    
    # Check initial state
    assert ds.num_features == 1
    
    new_features = np.array([2.0, 3.0])
    target = 6
    
    # Note: In a real implementation, setting new features would likely update _num_features
    # based on the new feature size, but here we verify the update mechanism.
    ds.add_samplet('sample1', new_features, target, overwrite=True)

    assert ds._data['sample1'] is new_features
    assert ds._targets['sample1'] == 6
    # Assuming internal logic updates num_features based on the last added samplet
    assert ds.num_features == 2 

def test_add_samplet_feature_dim_mismatch_raises_error():
    """Test ValueError when new features have a different dimensionality than existing ones."""
    ds = TestDataset()
    ds.add_samplet('sample1', np.array([1.0, 2.0]), 5)
    
    # Attempt to add samplet with 3 features
    features_mismatch = np.array([3.0, 4.0, 5.0])
    
    # This test relies on the internal `_check_features` and related logic 
    # (which must raise an error if dimensions don't match the established _num_features)
    with pytest.raises(ValueError):
        ds.add_samplet('sample2', features_mismatch, 6)

def test_add_samplet_feature_names_mismatch_raises_error():
    """Test ValueError when provided feature names conflict with existing established names."""
    ds = TestDataset()
    ds.add_samplet('sample1', np.array([1.0, 2.0]), 5, feature_names=['A', 'B'])
    
    # Attempt to add samplet with feature names of a different length
    new_names = ['X']
    features = np.array([3.0])

    with pytest.raises(InvalidFeatureNamesException):
        ds.add_samplet('sample2', features, 6, feature_names=new_names)

def test_add_samplet_attribute_single_value():
    """Test adding attributes using a single string name."""
    ds = TestDataset()
    ds.add_samplet('sample1', np.array([1.0]), 5)
    
    # Add a single attribute
    ds.add_samplet('sample1', np.array([1.0]), 5, attr_names='source', attr_values='manual')
    
    assert 'source' in ds._attributes['sample1']
    assert ds._attributes['sample1']['source'] == 'manual'

def test_add_samplet_attribute_list_values_success():
    """Test adding multiple attributes using lists for names and values."""
    ds = TestDataset()
    ds.add_samplet('sample1', np.array([1.0]), 5)
    
    attr_names = ['source', 'status']
    attr_values = ['external', 1]
    
    ds.add_samplet('sample1', np.array([1.0]), 5, attr_names=attr_names, attr_values=attr_values)
    
    assert 'source' in ds._attributes['sample1']
    assert ds._attributes['sample1']['source'] == 'external'
    assert 'status' in ds._attributes['sample1']
    assert ds._attributes['sample1']['status'] == 1

def test_add_samplet_attribute_list_values_mismatch_raises_error():
    """Test ValueError when attribute names and values lists are of unequal length."""
    ds = TestDataset()
    ds.add_samplet('sample1', np.array([1.0]), 5)
    
    attr_names = ['source', 'status']
    attr_values = ['external'] # Too short
    
    with pytest.raises(ValueError, match='attr_values also must be a list of same length'):
        ds.add_samplet('sample1', np.array([1.0]), 5, attr_names=attr_names, attr_values=attr_values)

def test_add_samplet_attribute_list_names_but_value_is_not_iterable_raises_error():
    """Test ValueError when attr_names is a list but attr_values is a single scalar."""
    ds = TestDataset()
    ds.add_samplet('sample1', np.array([1.0]), 5)
    
    attr_names = ['source', 'status']
    attr_values = 'manual' # Not iterable
    
    with pytest.raises(ValueError, match='attr_values also must be a list of same length'):
        ds.add_samplet('sample1', np.array([1.0]), 5, attr_names=attr_names, attr_values=attr_values)

def test_add_samplet_feature_names_none_handles_initial_feature_names():
    """Test that feature names are not set if None for the first samplet."""
    ds = TestDataset()
    features = np.array([1.0, 2.0])
    
    ds.add_samplet('sample1', features, 5)
    assert ds._feature_names is None

    # Subsequent samplet with names should set them
    ds.add_samplet('sample2', np.array([3.0, 4.0]), 6, feature_names=['C', 'D'])
    assert ds._feature_names == ['C', 'D']
