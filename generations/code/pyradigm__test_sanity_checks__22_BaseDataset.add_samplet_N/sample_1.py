import pytest
import numpy as np
from abc import ABC
from typing import Any, List, Union

# --- Mocking the BaseDataset environment ---
# Since we don't have the full pyradigm implementation, we must create a concrete 
# subclass that mimics the necessary internal state and dependency methods 
# to allow add_samplet to run without AttributeError.

class MockBaseDataset(ABC):
    """
    A mock implementation of BaseDataset used for testing add_samplet.
    It provides minimal storage and necessary mock implementations 
    for internal checks.
    """
    def __init__(self, target_type=float, dtype=np.float64, allow_nan_inf=False, encode_nonnumeric=False):
        self._data = {}
        self._targets = {}
        self._feature_names = None
        self._num_features = 0

    # Minimal mock implementations for the private methods called by add_samplet
    def _check_id(self, samplet_id: str) -> str:
        # Simple mock: assume ID is always valid for this test environment
        return samplet_id

    def _check_features(self, features: Union[list, np.ndarray]) -> np.ndarray:
        if isinstance(features, list):
            return np.array(features, dtype=np.float64)
        return features

    def _check_target(self, target: Union[int, str]) -> Any:
        # Simple mock: assume target is always valid
        return target

    def _check_feature_names(self, feature_names: Union[List[str], None], nfeats: int) -> None:
        # Simple mock: assume feature names are always valid
        pass

    def add_attr(self, name: Union[str, List[str]], samplet_id: str, value: Any) -> None:
        # Minimal mock implementation for attribute addition
        if isinstance(name, str):
            if samplet_id not in self._data:
                self._data[samplet_id] = {}
            self._data[samplet_id][name] = value
        else:
            # For list of names
            for attr_name, attr_value in zip(name, value):
                if samplet_id not in self._data:
                    self._data[samplet_id] = {}
                self._data[samplet_id][attr_name] = attr_value

    # The method under test (copied from the prompt)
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
            raise ValueError('{} already exists in this dataset!'.format(samplet_id))

        features = self._check_features(features)
        target = self._check_target(target)
        nfeats = features.size if isinstance(features, np.ndarray) \
            else len(features)
        
        # We must check names against existing ones, which is mocked to pass
        feature_names = self._check_feature_names(feature_names, nfeats) 

        self._data[samplet_id] = features
        self._targets[samplet_id] = target
        self._num_features = nfeats
        # The original implementation had a redundant assignment here, 
        # but we follow it for faithfulness:
        self._targets[samplet_id] = target 
        
        if feature_names is not None and self._feature_names is None:
            self._feature_names = feature_names

        # Check for attribute addition
        if attr_names is not None:
            # Helper function used in the original code (must be mocked or defined)
            def is_iterable_but_not_str(x):
                return isinstance(x, (list, tuple)) and not isinstance(x, str)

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


# --- Pytest Setup ---

@pytest.fixture
def dataset():
    """Fixture to provide a fresh BaseDataset instance before each test."""
    return MockBaseDataset()

# --- Test Cases ---

def test_add_samplet_basic_success(dataset: MockBaseDataset):
    """Test successful addition of a samplet with minimal data."""
    features = [1.0, 2.0, 3.0]
    target = 5
    
    dataset.add_samplet("s1", features, target)

    assert "s1" in dataset._data
    assert dataset._targets["s1"] == 5
    assert dataset._data["s1"].shape == (3,)

def test_add_samplet_success_with_feature_names(dataset: MockBaseDataset):
    """Test successful addition where feature names are provided."""
    features = np.array([10, 20])
    target = 'A'
    names = ["f1", "f2"]

    dataset.add_samplet("s2", features, target, feature_names=names)

    assert dataset._feature_names == ["f1", "f2"]
    assert "s2" in dataset._data

def test_add_samplet_overwrite_success(dataset: MockBaseDataset):
    """Test successful overwrite of an existing samplet."""
    
    # 1. Add initial samplet
    dataset.add_samplet("s3", [1.0], 1)
    
    # 2. Overwrite with new data
    new_features = [99.0]
    new_target = 2
    dataset.add_samplet("s3", new_features, new_target, overwrite=True)

    assert dataset._targets["s3"] == 2
    # Note: In this mock setup, _data stores the numpy array, 
    # so we check the value of the array.
    assert np.allclose(dataset._data["s3"], [99.0])


def test_add_samplet_id_conflict_failure(dataset: MockBaseDataset):
    """Test failure when samplet_id already exists and overwrite=False."""
    
    # 1. Add initial samplet
    dataset.add_samplet("s4", [1.0], 1)

    # 2. Attempt to add the same ID without overwrite
    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet("s4", [2.0], 2, overwrite=False)
    
    assert "s4 already exists in this dataset!" in str(excinfo.value)


def test_add_samplet_attribute_handling_list_input(dataset: MockBaseDataset):
    """Test adding attributes when both names and values are lists."""
    features = [1, 2]
    target = 1
    attr_names = ["color", "size"]
    attr_values = ["red", 10]

    dataset.add_samplet("s5", features, target, attr_names=attr_names, attr_values=attr_values)

    assert "s5" in dataset._data
    assert "color" in dataset._data["s5"]
    assert dataset._data["s5"]["color"] == "red"
    assert dataset._data["s5"]["size"] == 10


def test_add_samplet_attribute_handling_string_input(dataset: MockBaseDataset):
    """Test adding attributes when attr_names is a single string."""
    features = [1, 2]
    target = 1
    attr_name = "category"
    attr_value = "high"

    dataset.add_samplet("s6", features, target, attr_names=attr_name, attr_values=attr_value)

    assert "s6" in dataset._data
    assert "category" in dataset._data["s6"]
    assert dataset._data["s6"]["category"] == "high"


def test_add_samplet_attribute_handling_mismatch_length_failure(dataset: MockBaseDataset):
    """Test failure when list of attribute names and values are mismatched in length."""
    features = [1, 2]
    target = 1
    
    attr_names = ["a", "b"]
    attr_values = ["c"] # Too short

    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet("s7", features, target, attr_names=attr_names, attr_values=attr_values)

    assert 'attr_values also must be a list of same length' in str(excinfo.value)
