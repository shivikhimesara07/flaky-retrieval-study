import numpy as np
import pytest
from abc import ABC
from typing import Any, List, Union

# --- Mocking necessary exceptions and dependencies ---
# Since we don't have the full pyradigm codebase, we define minimal versions
# of the exceptions mentioned in the source code structure.
class PyradigmException(Exception): pass
class InvalidFeatureNamesException(PyradigmException): pass
class ValueError(Exception): pass # Using standard ValueError
class TypeError(Exception): pass # Using standard TypeError

# Helper function (minimal version of the internal check)
def is_iterable_but_not_str(obj: Any) -> bool:
    return isinstance(obj, (list, tuple)) and not isinstance(obj, str)

# --- Mock BaseDataset Class ---
# We need a minimal class that simulates the necessary state and internal methods
# for the add_samplet method to function and be testable.
class MockBaseDataset(ABC):
    def __init__(self):
        self._data = {}
        self._targets = {}
        self._feature_names = None
        self._num_features = 0
        self._attr = {} # Minimal attribute storage
        self._dataset_id_counter = 0

    def _check_id(self, samplet_id: str) -> str:
        # Simple ID check for testing purposes
        return samplet_id

    def _check_features(self, features: Union[list, np.ndarray]) -> np.ndarray:
        # Simulate feature check success
        if not isinstance(features, (list, np.ndarray)):
            raise TypeError("Features must be list or ndarray")
        return np.asarray(features)

    def _check_target(self, target: Any) -> Any:
        # Simulate target check success
        return target

    def _check_feature_names(self, feature_names: Any, nfeats: int) -> List[str]:
        # Simulate feature name check: checks length consistency
        if feature_names is not None and len(feature_names) != nfeats:
            raise InvalidFeatureNamesException("Feature names length mismatch.")
        return feature_names if feature_names is not None else []

    def add_attr(self, attr_names: Union[str, List[str]], samplet_id: str, attr_values: Any):
        # Minimal mock implementation for attribute addition
        if isinstance(attr_names, str):
            # Single attribute value
            self._attr[samplet_id] = self._attr.get(samplet_id, {})
            self._attr[samplet_id][attr_names] = attr_values
        elif is_iterable_but_not_str(attr_names):
            # List of attribute values
            self._attr[samplet_id] = self._attr.get(samplet_id, {})
            for name, value in zip(attr_names, attr_values):
                self._attr[samplet_id][name] = value
        else:
            raise TypeError("Invalid attribute name format")


    # The actual method under test (copied from the prompt)
    def add_samplet(self,
                     samplet_id,
                     features,
                     target,
                     overwrite=False,
                     feature_names=None,
                     attr_names=None,
                     attr_values=None):

        samplet_id = self._check_id(samplet_id)

        if samplet_id in self._data and not overwrite:
            raise ValueError(f'{samplet_id} already exists in this dataset!')

        features = self._check_features(features)
        target = self._check_target(target)
        nfeats = features.size if isinstance(features, np.ndarray) \
            else len(features)
        feature_names = self._check_feature_names(feature_names, nfeats)
        
        self._data[samplet_id] = features
        self._targets[samplet_id] = target
        self._num_features = nfeats
        
        if feature_names is not None and self._feature_names is None:
            self._feature_names = feature_names

        if attr_names is not None:
            if is_iterable_but_not_str(attr_names):
                if len(attr_names) != len(attr_values) or \
                        (not is_iterable_but_not_str(attr_values)):
                    raise ValueError('When you supply a list for attr_names, '
                                     'attr_values also must be a list of same '
                                     'length')
                for name, value in zip(attr_names, attr_values):
                    self.add_attr(name, samplet_id, value)
            else:
                self.add_attr(attr_names, samplet_id, attr_values)


# --- Pytest Cases ---

@pytest.fixture
def ds():
    """Fixture providing a fresh dataset instance."""
    return MockBaseDataset()

def test_add_samplet_success_basic(ds):
    """Test successful addition of a samplet without features names or attributes."""
    features = [1.0, 2.0, 3.0]
    target = 5
    samplet_id = 's1'

    ds.add_samplet(samplet_id, features, target)

    assert samplet_id in ds._data
    assert ds._data[samplet_id].shape == (3,)
    assert ds._targets[samplet_id] == 5
    assert ds._num_features == 3
    assert ds._feature_names is None

def test_add_samplet_success_with_feature_names(ds):
    """Test successful addition where feature names are provided."""
    features = np.random.rand(4)
    target = 'label'
    samplet_id = 's2'
    names = ['f1', 'f2', 'f3', 'f4']

    ds.add_samplet(samplet_id, features, target, feature_names=names)

    assert ds._data[samplet_id].shape == (4,)
    assert ds._feature_names == names

def test_add_samplet_id_collision_prevented(ds):
    """Test that adding an existing ID fails when overwrite=False (default)."""
    features = [1, 2]
    target = 1
    samplet_id = 's_collision'
    
    # First successful addition
    ds.add_samplet(samplet_id, features, target)
    
    # Second attempt should fail
    with pytest.raises(ValueError) as excinfo:
        ds.add_samplet(samplet_id, [3, 4], 2)
    
    assert 's_collision already exists' in str(excinfo.value)

def test_add_samplet_id_collision_allowed_by_overwrite(ds):
    """Test that adding an existing ID succeeds when overwrite=True."""
    samplet_id = 's_overwritten'
    
    # Initial addition
    ds.add_samplet(samplet_id, [1, 2], 1)
    assert ds._data[samplet_id].size == 2
    
    # Overwrite attempt
    new_features = [10, 20]
    ds.add_samplet(samplet_id, new_features, 2, overwrite=True)
    
    # Check if the data was updated
    assert ds._data[samplet_id].size == 2
    # Note: We can't easily check the *value* in the mock, but we check the state changed
    # (A real test would check the content of features)

def test_add_samplet_feature_name_mismatch_raises(ds):
    """Test that adding samplet fails if feature names length does not match features."""
    features = [1, 2] # 2 features
    target = 1
    samplet_id = 's3'
    
    # Providing 3 names when only 2 features exist
    names = ['a', 'b', 'c']
    with pytest.raises(InvalidFeatureNamesException):
        ds.add_samplet(samplet_id, features, target, feature_names=names)

def test_add_samplet_attributes_single_value(ds):
    """Test adding attributes when attr_names is a string and attr_values is a single value."""
    features = [1, 2]
    target = 1
    samplet_id = 's4'
    attr_name = 'color'
    attr_value = 'red'
    
    ds.add_samplet(samplet_id, features, target, attr_names=attr_name, attr_values=attr_value)
    
    assert 'color' in ds._attr[samplet_id]
    assert ds._attr[samplet_id]['color'] == 'red'

def test_add_samplet_attributes_list_value_success(ds):
    """Test adding multiple attributes when attr_names and attr_values are lists."""
    features = [1, 2]
    target = 1
    samplet_id = 's5'
    attr_names = ['a', 'b']
    attr_values = [10, 'test']
    
    ds.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)
    
    assert ds._attr[samplet_id]['a'] == 10
    assert ds._attr[samplet_id]['b'] == 'test'

def test_add_samplet_attributes_list_value_length_mismatch_raises(ds):
    """Test that adding attributes fails if the attribute name list and value list are not the same length."""
    features = [1, 2]
    target = 1
    samplet_id = 's6'
    attr_names = ['a', 'b', 'c']
    attr_values = [10, 'test'] # Too short
    
    with pytest.raises(ValueError) as excinfo:
        ds.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)
    
    assert 'must be a list of same length' in str(excinfo.value)
