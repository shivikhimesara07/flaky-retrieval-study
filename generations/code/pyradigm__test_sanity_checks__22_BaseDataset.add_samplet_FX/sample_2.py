from abc import ABC
from typing import Any, List
import numpy as np
import pytest

# --- Setup Mocking/Concrete Class for Testing ---
# Since BaseDataset is an ABC and relies on internal methods (_check_id, 
# _check_features, _check_target, self.add_attr, etc.), we create a concrete 
# subclass that overrides or mimics these dependencies for testing purposes.

class MockBaseDataset(ABC):
    """A concrete mock of BaseDataset for testing add_samplet logic."""
    def __init__(self, target_type=float, dtype=np.float64, allow_nan_inf=False):
        self._target_type = target_type
        self._dtype = dtype
        self._allow_nan_inf = allow_nan_inf
        
        # Internal state storage (simulating actual BaseDataset fields)
        self._data = {}
        self._targets = {}
        self._num_features = 0
        self._feature_names = None
        self._attributes = {} # Store attributes for verification

    # Helper methods assumed to exist in BaseDataset
    def _check_id(self, samplet_id):
        # Basic ID check (assuming it passes unless it's already present and overwrite=False)
        return samplet_id

    def _check_features(self, features):
        if self._num_features > 0 and features.size != self._num_features:
            raise ValueError("Feature dimensionality mismatch.")
        # Simulate the check raising an error if dimensions are wrong
        return features

    def _check_target(self, target):
        # Simple check for target type compatibility
        if self._num_features > 0 and not isinstance(target, self._target_type):
            raise TypeError("Target type mismatch.")
        return target

    def _check_feature_names(self, feature_names, nfeats):
        if self._feature_names is not None and feature_names != self._feature_names:
            raise ValueError("Feature name mismatch.")
        
        # If features exist but no names were provided, we must ensure names are provided if they are being added
        if self._num_features > 0 and self._feature_names is None and feature_names is not None:
            if len(feature_names) != nfeats:
                raise ValueError("Feature name count mismatch.")
        
        return feature_names

    def add_attr(self, name: Any, samplet_id: str, value: Any):
        """Simulates adding an attribute."""
        if samplet_id not in self._attributes:
            self._attributes[samplet_id] = {}
        self._attributes[samplet_id][name] = value

    # Method under test
    def add_samplet(self,
                     samplet_id,
                     features,
                     target,
                     overwrite=False,
                     feature_names=None,
                     attr_names=None,
                     attr_values=None):
        """Adds a new samplet to the dataset with its features, label and class ID."""

        samplet_id = self._check_id(samplet_id)

        # 1. Check for ID conflict
        if samplet_id in self._data and not overwrite:
            raise ValueError('{} already exists in this dataset!'.format(samplet_id))

        # 2. Check features and target
        features = self._check_features(features)
        target = self._check_target(target)
        
        nfeats = features.size if isinstance(features, np.ndarray) \
            else len(features)
        
        # 3. Check feature names
        feature_names = self._check_feature_names(feature_names, nfeats)
        
        # 4. Data storage
        self._data[samplet_id] = features
        self._targets[samplet_id] = target
        self._num_features = nfeats
        
        # 5. Feature name initialization
        if feature_names is not None and self._feature_names is None:
            self._feature_names = feature_names

        # 6. Attribute handling
        if attr_names is not None:
            is_attr_names_iterable = isinstance(attr_names, (list, tuple)) and not isinstance(attr_names, str)
            is_attr_values_iterable = isinstance(attr_values, (list, tuple)) and not isinstance(attr_values, str)
            
            if is_attr_names_iterable:
                if len(attr_names) != len(attr_values) or not is_attr_values_iterable:
                    raise ValueError('When you supply a list for attr_names, '
                                     'attr_values also must be a list of same '
                                     'length')
                for name, value in zip(attr_names, attr_values):
                    self.add_attr(name, samplet_id, value)
            else:
                # Single attribute name provided
                self.add_attr(attr_names, samplet_id, attr_values)

# --- Test Suite ---

@pytest.fixture
def ds():
    """Provides a clean Dataset instance for each test."""
    return MockBaseDataset(target_type=int)

def test_add_samplet_success_basic(ds):
    """Test successful addition of a single samplet without extra metadata."""
    features = np.array([1.0, 2.0])
    target = 5
    
    ds.add_samplet('id_1', features, target)
    
    assert 'id_1' in ds._data
    assert ds._data['id_1'].tolist() == [1.0, 2.0]
    assert ds._targets['id_1'] == 5
    assert ds._num_features == 2
    assert ds._feature_names is None

def test_add_samplet_success_with_feature_names(ds):
    """Test successful addition when feature names are provided."""
    features = np.array([1.0, 2.0])
    target = 5
    names = ['feat_a', 'feat_b']
    
    ds.add_samplet('id_1', features, target, feature_names=names)
    
    assert ds._feature_names == names

def test_add_samplet_success_with_attributes_scalar(ds):
    """Test successful addition when a single attribute name and scalar value are provided."""
    features = np.array([1.0])
    target = 5
    attr_name = 'city'
    attr_value = 'London'
    
    ds.add_samplet('id_1', features, target, attr_names=attr_name, attr_values=attr_value)
    
    assert 'id_1' in ds._attributes
    assert ds._attributes['id_1']['city'] == 'London'

def test_add_samplet_success_with_attributes_list(ds):
    """Test successful addition when multiple attribute names and values are provided."""
    features = np.array([1.0])
    target = 5
    attr_names = ['color', 'size']
    attr_values = ['red', 10]
    
    ds.add_samplet('id_1', features, target, attr_names=attr_names, attr_values=attr_values)
    
    assert 'id_1' in ds._attributes
    assert ds._attributes['id_1']['color'] == 'red'
    assert ds._attributes['id_1']['size'] == 10

def test_add_samplet_success_overwrite(ds):
    """Test successful overwrite of an existing samplet."""
    # First samplet
    ds.add_samplet('id_1', np.array([1.0]), 5)
    
    # Second samplet (overwrite)
    new_features = np.array([99.0])
    ds.add_samplet('id_1', new_features, 10, overwrite=True)
    
    assert ds._data['id_1'].tolist() == [99.0]
    assert ds._targets['id_1'] == 10

# --- Failure Cases ---

def test_add_samplet_id_conflict_failure(ds):
    """Test that adding a samplet with a non-overwrite ID fails."""
    ds.add_samplet('id_1', np.array([1.0]), 5)
    
    with pytest.raises(ValueError, match='id_1 already exists'):
        ds.add_samplet('id_1', np.array([2.0]), 6)

def test_add_samplet_feature_dimension_mismatch(ds):
    """Test that adding a samplet with incompatible feature dimension fails."""
    ds.add_samplet('id_1', np.array([1.0, 2.0]), 5)
    
    with pytest.raises(ValueError, match='Feature dimensionality mismatch'):
        # Trying to add a 3-feature samplet
        ds.add_samplet('id_2', np.array([1.0, 2.0, 3.0]), 6)

def test_add_samplet_feature_name_mismatch(ds):
    """Test that adding a samplet with incompatible feature names fails."""
    # Setup dataset with 2 features and specific names
    ds.add_samplet('id_1', np.array([1.0, 2.0]), 5, feature_names=['a', 'b'])
    
    with pytest.raises(ValueError, match='Feature name mismatch'):
        # Try to add a new samplet with different names
        ds.add_samplet('id_2', np.array([3.0, 4.0]), 6, feature_names=['x', 'y'])

def test_add_samplet_target_type_mismatch(ds):
    """Test that adding a samplet with incompatible target type fails."""
    # Dataset is initialized to expect integer targets (int)
    ds.add_samplet('id_1', np.array([1.0]), 5)
    
    # Try to add a float target
    with pytest.raises(TypeError, match='Target type mismatch'):
        ds.add_samplet('id_2', np.array([2.0]), 5.5)

def test_add_samplet_attribute_list_mismatch_length(ds):
    """Test failure when attribute names list and values list are of unequal length."""
    features = np.array([1.0])
    target = 5
    
    attr_names = ['a', 'b']
    attr_values = [1] # Only one value
    
    with pytest.raises(ValueError, match='must be a list of same length'):
        ds.add_samplet('id_1', features, target, attr_names=attr_names, attr_values=attr_values)

# Optional: Test handling of NumPy arrays vs Python lists for features
def test_add_samplet_features_list_input(ds):
    """Test that features can be passed as a standard Python list."""
    features = [1.0, 2.0]
    target = 5
    
    ds.add_samplet('id_1', features, target)
    
    # Since _check_features converts the input, we verify the internal storage handles it.
    # Assuming _check_features ensures features are an array before storage
    assert ds._targets['id_1'] == 5
    assert ds._num_features == 2
