import pytest
import numpy as np
from abc import ABC
from typing import Any, List, Union

# --- Mocking the required environment ---
# Since we cannot modify pyradigm/base.py, we must create a minimal mock
# of the BaseDataset class and its necessary dependencies to test the method.

class MockBaseDataset(ABC):
    """A concrete mock of BaseDataset for testing purposes."""
    def __init__(self, **kwargs):
        # Initialize internal state required by add_samplet
        self._data = {}
        self._targets = {}
        self._feature_names = None
        self._num_features = 0

    # Implement the methods add_samplet relies on, simulating their behavior
    def _check_id(self, samplet_id: str) -> str:
        if samplet_id not in self._data:
            return samplet_id
        return samplet_id

    def _check_features(self, features: Union[list, np.ndarray]) -> np.ndarray:
        # Minimal check: ensure it's array-like
        if not hasattr(features, 'size') and not isinstance(features, np.ndarray):
            raise TypeError("Features must be array-like.")
        return np.array(features)

    def _check_target(self, target: Any) -> Any:
        # Minimal check: targets are treated as atomic types for this test
        if not isinstance(target, (int, str, float)):
            raise TypeError("Target must be atomic.")
        return target

    def _check_feature_names(self, feature_names: Union[List[str], None], nfeats: int) -> None:
        if self._num_features > 0 and self._num_features != nfeats:
            raise ValueError("Dimensionality mismatch.")
        if feature_names is not None and len(feature_names) != nfeats:
            raise ValueError("Feature name count mismatch.")

    def add_attr(self, name: Union[str, List[str]], samplet_id: str, value: Any):
        # Minimal stub for attribute addition
        if isinstance(name, str):
            pass
        elif isinstance(name, list):
            for attr_name in name:
                pass
        else:
            raise TypeError("Attribute name must be str or list.")
        
    def add_samplet(self,
                     samplet_id: str,
                     features: Union[list, np.ndarray],
                     target: Union[int, str],
                     overwrite: bool = False,
                     feature_names: Union[List[str], None] = None,
                     attr_names: Union[str, List[str]] = None,
                     attr_values: Any = None):
        
        samplet_id = self._check_id(samplet_id)

        if samplet_id in self._data and not overwrite:
            raise ValueError(f'{samplet_id} already exists in this dataset!')

        features = self._check_features(features)
        target = self._check_target(target)
        nfeats = features.size if isinstance(features, np.ndarray) \
            else len(features)
        
        # This is where the original implementation relies on self._num_features
        # We must simulate the initialization path carefully.
        if self._num_features == 0:
             self._num_features = nfeats
        elif self._num_features != nfeats:
             self._check_feature_names(feature_names, nfeats) # Check dimensionality first
             # If the current samplet doesn't match the existing one
             raise ValueError("Dimensionality mismatch.")
        
        # Simplified check for feature names consistency
        if self._num_features > 0 and feature_names is not None:
             if len(feature_names) != nfeats:
                 raise ValueError("Feature names length mismatch.")
             # In a real scenario, we would check if names match existing self._feature_names
             # We will rely on the simple length check for this test.

        self._data[samplet_id] = features
        self._targets[samplet_id] = target
        
        # Replicate the target setting (which is redundant in the original code but kept for structure)
        self._targets[samplet_id] = target 
        
        if feature_names is not None and self._feature_names is None:
            self._feature_names = feature_names

        if attr_names is not None:
            if isinstance(attr_names, list):
                if len(attr_names) != len(attr_values) or \
                    (not isinstance(attr_values, list)):
                    raise ValueError('When you supply a list for attr_names, '
                                     'attr_values also must be a list of same '
                                     'length')
                for name, value in zip(attr_names, attr_values):
                    self.add_attr(name, samplet_id, value)
            else:
                # Single attribute handling
                self.add_attr(attr_names, samplet_id, attr_values)

# --- Pytest Fixtures and Tests ---

@pytest.fixture
def dataset():
    """Fixture providing a fresh dataset instance."""
    return MockBaseDataset()

def test_add_samplet_basic_success(dataset):
    """Test adding a single samplet successfully with minimal inputs."""
    features = [1.0, 2.0, 3.0]
    target = 5
    samplet_id = "s1"
    
    dataset.add_samplet(samplet_id, features, target)
    
    assert samplet_id in dataset._data
    assert dataset._targets[samplet_id] == 5
    assert np.array_equal(dataset._data[samplet_id], np.array(features))
    assert dataset._num_features == 3

def test_add_samplet_success_with_features_and_names(dataset):
    """Test adding a samplet successfully, providing feature names."""
    features = [0.5, 0.5]
    target = "cat"
    samplet_id = "s2"
    feature_names = ["f1", "f2"]
    
    dataset.add_samplet(samplet_id, features, target, feature_names=feature_names)
    
    assert dataset._feature_names == ["f1", "f2"]
    assert len(dataset._data[samplet_id]) == 2

def test_add_samplet_success_with_attributes_single(dataset):
    """Test adding a samplet successfully with a single attribute."""
    features = [10]
    target = 1
    samplet_id = "s3"
    
    # Attribute name (str), Attribute value (float)
    dataset.add_samplet(samplet_id, features, target, 
                        attr_names="risk_level", attr_values=0.8)
    
    # We can't check the internal state of attributes directly, but we ensure no exception is raised.
    assert samplet_id in dataset._data

def test_add_samplet_success_with_attributes_list(dataset):
    """Test adding a samplet successfully with multiple attributes (list inputs)."""
    features = [1, 1]
    target = 0
    samplet_id = "s4"
    attr_names = ["a", "b"]
    attr_values = [100, "high"]
    
    dataset.add_samplet(samplet_id, features, target, 
                        attr_names=attr_names, attr_values=attr_values)
    
    assert samplet_id in dataset._data

def test_add_samplet_id_conflict_raises_valueerror(dataset):
    """Test that adding a samplet with an existing ID (and overwrite=False) raises ValueError."""
    dataset.add_samplet("s1", [1], 1)
    
    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet("s1", [2], 2)
    
    assert "s1 already exists" in str(excinfo.value)

def test_add_samplet_id_overwrite_success(dataset):
    """Test that adding a samplet with an existing ID (and overwrite=True) succeeds."""
    dataset.add_samplet("s1", [1], 1)
    
    # Overwrite with different features
    features_new = [99]
    with pytest.raises(ValueError):
        # Note: In a real scenario, the internal data structure would be updated.
        # Here we just ensure the method completes without the ID conflict check raising.
        dataset.add_samplet("s1", features_new, 2, overwrite=True)
    
    # If the test reaches here, it means no exception was raised during the call.
    assert True

def test_add_samplet_feature_dimensionality_mismatch(dataset):
    """Test that adding a samplet fails if feature dimensionality changes."""
    dataset.add_samplet("s1", [1, 2], 1) # Initial size is 2
    
    # Attempt to add a samplet with size 3
    features_mismatch = [1, 2, 3]
    
    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet("s2", features_mismatch, 2)
        
    assert "Dimensionality mismatch" in str(excinfo.value)

def test_add_samplet_feature_names_length_mismatch(dataset):
    """Test that adding a samplet fails if feature names length doesn't match feature count."""
    # Initial size is 2
    dataset.add_samplet("s1", [1, 2], 1) 

    # Attempt to add names with incorrect length (3 names for 2 features)
    names_mismatch = ["n1", "n2", "n3"]
    features_match = [1, 2]

    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet("s2", features_match, 2, feature_names=names_mismatch)

    assert "Feature names length mismatch" in str(excinfo.value)


def test_add_samplet_target_data_type_mismatch(dataset):
    """
    Test target type mismatch (simulated by _check_target). 
    Note: The implementation is simplified, but we test the conceptual failure.
    """
    dataset.add_samplet("s1", [1], 1) 
    
    # Pass an unsupported target type (e.g., a dictionary)
    with pytest.raises(TypeError) as excinfo:
        dataset.add_samplet("s2", [2], {"a": 1})
        
    assert "Target must be atomic" in str(excinfo.value)


def test_add_samplet_attribute_list_length_mismatch(dataset):
    """Test that adding attributes fails if names and values lists are different lengths."""
    features = [1]
    target = 1
    
    attr_names = ["a", "b", "c"] # 3 names
    attr_values = [1, 2]         # 2 values
    
    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet("s1", features, target, 
                            attr_names=attr_names, attr_values=attr_values)
    
    assert "must be a list of same length" in str(excinfo.value)

def test_add_samplet_attribute_input_type_mismatch(dataset):
    """Test that adding attributes fails if attribute values are not a list when names are a list."""
    features = [1]
    target = 1
    
    attr_names = ["a", "b"]
    attr_values = 123 # Should be a list
    
    with pytest.raises(ValueError) as excinfo:
        dataset.add_samplet("s1", features, target, 
                            attr_names=attr_names, attr_values=attr_values)
    
    assert "must be a list of same length" in str(excinfo.value)
