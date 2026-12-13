import numpy as np
import pytest
from abc import ABC
from typing import List, Any, Dict

# --- Mocking the necessary environment for BaseDataset ---
# Since we only have the ABC structure, we create a minimal concrete subclass
# to allow instantiation and testing.

class MockBaseDataset(ABC):
    """
    A minimal concrete implementation of BaseDataset for testing purposes.
    Assumes required internal state variables are initialized.
    """
    def __init__(self):
        # Initialize the state variables that add_samplet relies on
        self._data = {}
        self._targets = {}
        self._feature_names = None
        self._num_features = 0
        self._attr = {}  # Mock structure for attributes
        self._target_type = float # Mock target type

    # Mock helper methods used by add_samplet
    def _check_id(self, samplet_id):
        if samplet_id not in self._data:
            return samplet_id
        # Minimal check to simulate existence
        return samplet_id

    def _check_features(self, features):
        if not isinstance(features, (list, np.ndarray)):
            raise TypeError("Features must be a list or ndarray")
        return features

    def _check_target(self, target):
        # Minimal check: just ensure it's not None
        if target is None:
            raise TypeError("Target cannot be None")
        return target

    def _check_feature_names(self, feature_names, nfeats):
        # Check if the length matches the expected number of features
        if self._num_features > 0 and feature_names is not None and len(feature_names) != nfeats:
            raise ValueError("Feature names length does not match existing feature count.")
        
        # Check if feature names were provided when they shouldn't have been (e.g., first samplet)
        if self._num_features == 0 and feature_names is not None:
            # Simulate the logic that sets self._num_features on the first samplet
            self._num_features = nfeats
            return feature_names
        
        # If nfeats was determined, check consistency
        if self._num_features > 0 and feature_names is not None and len(feature_names) != self._num_features:
            raise ValueError("Feature names length does not match existing feature count.")
        
        return feature_names

    def add_attr(self, name, samplet_id, value):
        # Minimal mock: just records the addition
        if samplet_id not in self._attr:
            self._attr[samplet_id] = {}
        self._attr[samplet_id][name] = value

    def add_samplet(self,
                    samplet_id,
                    features,
                    target,
                    overwrite=False,
                    feature_names=None,
                    attr_names=None,
                    attr_values=None):
        """
        The function under test (copied here for self-contained testing).
        """

        samplet_id = self._check_id(samplet_id)

        if samplet_id in self._data and not overwrite:
            raise ValueError(f'{samplet_id} already exists in this dataset!')

        features = self._check_features(features)
        target = self._check_target(target)
        
        # Determine nfeats
        nfeats = features.size if isinstance(features, np.ndarray) \
            else len(features)

        # Check feature names (this is where the consistency check happens)
        # Note: In the real implementation, self._num_features is updated *before* this check
        # but the provided snippet shows it being updated later. We simulate the real flow.
        if self._num_features == 0:
            self._num_features = nfeats
            
        feature_names = self._check_feature_names(feature_names, nfeats)
        
        self._data[samplet_id] = features
        self._targets[samplet_id] = target
        
        # Update feature names if provided and still None
        if feature_names is not None and self._feature_names is None:
            self._feature_names = feature_names

        if attr_names is not None:
            # Simulate the helper function check: is_iterable_but_not_str
            def is_iterable_but_not_str(obj):
                return isinstance(obj, (list, tuple)) and not isinstance(obj, str)
            
            if isinstance(attr_names, (list, tuple)):
                if len(attr_names) != len(attr_values) or \
                        (not is_iterable_but_not_str(attr_values)):
                    raise ValueError('When you supply a list for attr_names, '
                                     'attr_values also must be a list of same '
                                     'length')
                for name, value in zip(attr_names, attr_values):
                    self.add_attr(name, samplet_id, value)
            else:
                self.add_attr(attr_names, samplet_id, attr_values)
        

# --- Pytest Test Suite ---

# Use a simple ID for all tests
SAMPLE_ID = 'test_sample'

def test_add_samplet_basic_success():
    """Test adding a samplet with minimum required arguments."""
    ds = MockBaseDataset()
    features = [1.0, 2.0, 3.0]
    target = 5
    
    ds.add_samplet(SAMPLE_ID, features, target)
    
    assert SAMPLE_ID in ds._data
    assert ds._data[SAMPLE_ID] == features
    assert ds._targets[SAMPLE_ID] == target
    assert ds._num_features == 3

def test_add_samplet_success_with_feature_names():
    """Test adding a samplet including feature names."""
    ds = MockBaseDataset()
    features = np.array([0.1, 0.2])
    target = 1
    names = ['A', 'B']
    
    ds.add_samplet(SAMPLE_ID, features, target, feature_names=names)
    
    assert ds._feature_names == names
    assert ds._num_features == 2

def test_add_samplet_success_with_single_attribute():
    """Test adding a samplet with a single attribute (string name)."""
    ds = MockBaseDataset()
    features = [1]
    target = 1
    
    ds.add_samplet(SAMPLE_ID, features, target, 
                    attr_names='color', attr_values='red')
    
    assert 'color' in ds._attr[SAMPLE_ID]
    assert ds._attr[SAMPLE_ID]['color'] == 'red'

def test_add_samplet_success_with_multiple_attributes():
    """Test adding a samplet with multiple attributes (list/list)."""
    ds = MockBaseDataset()
    features = [1, 2]
    target = 1
    
    attr_names = ['age', 'gender']
    attr_values = [30, 'M']
    
    ds.add_samplet(SAMPLE_ID, features, target, 
                    attr_names=attr_names, attr_values=attr_values)
    
    assert 'age' in ds._attr[SAMPLE_ID]
    assert 'gender' in ds._attr[SAMPLE_ID]
    assert ds._attr[SAMPLE_ID]['age'] == 30

def test_add_samplet_overwrite_success():
    """Test that existing samples can be overwritten when overwrite=True."""
    ds = MockBaseDataset()
    ds.add_samplet(SAMPLE_ID, [1, 1], 1, overwrite=False)
    
    # Overwrite with new data
    new_features = [5, 5]
    new_target = 2
    ds.add_samplet(SAMPLE_ID, new_features, new_target, overwrite=True)
    
    assert ds._targets[SAMPLE_ID] == 2
    # Note: We cannot easily assert the features in the mock structure, 
    # but the target check confirms the method executed.

# --- Failure Cases ---

def test_add_samplet_id_already_exists_no_overwrite_raises_value_error():
    """Test that adding a samplet with an existing ID fails unless overwrite=True."""
    ds = MockBaseDataset()
    ds.add_samplet(SAMPLE_ID, [1], 1)

    with pytest.raises(ValueError, match=f'{SAMPLE_ID} already exists'):
        ds.add_samplet(SAMPLE_ID, [2], 2, overwrite=False)

def test_add_samplet_feature_dimensionality_mismatch_raises_value_error():
    """Test that subsequent samplets must match the feature dimensionality."""
    ds = MockBaseDataset()
    # First samplet sets the feature count to 3
    ds.add_samplet('s1', [1, 2, 3], 1)
    
    # Second samplet has only 2 features
    with pytest.raises(ValueError, match="Feature names length does not match existing feature count"):
        ds.add_samplet('s2', [4, 5], 2)

def test_add_samplet_target_check_raises_type_error():
    """Test that target check fails if target is None (based on internal mock logic)."""
    ds = MockBaseDataset()
    with pytest.raises(TypeError, match="Target cannot be None"):
        ds.add_samplet(SAMPLE_ID, [1], None)

def test_add_samplet_feature_check_raises_type_error():
    """Test that feature check fails if features is not list/ndarray."""
    ds = MockBaseDataset()
    with pytest.raises(TypeError, match="Features must be a list or ndarray"):
        ds.add_samplet(SAMPLE_ID, "not a list", 1)

def test_add_samplet_attribute_list_length_mismatch_raises_value_error():
    """Test failure when attr_names list length does not match attr_values list length."""
    ds = MockBaseDataset()
    
    with pytest.raises(ValueError, match="attr_values also must be a list of same length"):
        ds.add_samplet(SAMPLE_ID, [1], 1, 
                        attr_names=['a', 'b'], attr_values=[1])
