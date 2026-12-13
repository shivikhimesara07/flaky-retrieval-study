from abc import ABC
import numpy as np
import pytest
from pyradigm.base import BaseDataset
from collections.abc import Iterable

# --- Helper Classes for Testing ---
# Since BaseDataset is an ABC, we create a concrete subclass for testing purposes.
class TestableDataset(BaseDataset):
    """A concrete implementation of BaseDataset for testing."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize internal structures used by add_samplet
        self._data = {}
        self._targets = {}
        self._feature_names = None
        # Mock the internal methods used by add_samplet to simplify testing
        self._check_id = lambda self, sid: sid
        self._check_features = lambda self, features: features
        self._check_target = lambda self, target: target
        self._check_feature_names = lambda self, names, nfeats: None
        # Mock add_attr to prevent complex dependency issues
        self.add_attr = lambda self, attr_name, samplet_id, attr_value: None

# --- Fixtures ---

@pytest.fixture
def clean_dataset():
    """Provides a fresh, clean TestableDataset instance."""
    return TestableDataset()

@pytest.fixture
def pre_populated_dataset(clean_dataset):
    """Provides a dataset with one existing samplet."""
    ds = clean_dataset
    ds.add_samplet('id_1', [1.0, 2.0], 1, overwrite=True)
    # Manually set the state to simulate the first successful add_samplet call
    ds._data['id_1'] = np.array([1.0, 2.0])
    ds._targets['id_1'] = 1
    ds._num_features = 2
    ds._feature_names = ['f1', 'f2']
    return ds

# --- Test Cases ---

def test_add_samplet_success_basic(clean_dataset):
    """Test successful addition of a samplet without attributes."""
    features = [5.0, 6.0]
    target = 100
    samplet_id = 'new_id'

    clean_dataset.add_samplet(samplet_id, features, target)

    # Verification checks
    assert samplet_id in clean_dataset._data
    assert clean_dataset._data[samplet_id].tolist() == features
    assert clean_dataset._targets[samplet_id] == target
    assert clean_dataset._num_features == 2

def test_add_samplet_success_with_features_and_names(clean_dataset):
    """Test successful addition where feature names are provided."""
    features = [1, 2]
    target = 1
    samplet_id = 'id_a'
    feature_names = ['x', 'y']

    clean_dataset.add_samplet(samplet_id, features, target, feature_names=feature_names)

    # Verification checks
    assert clean_dataset._feature_names == feature_names
    assert clean_dataset._num_features == 2

def test_add_samplet_success_with_attributes_list_input(clean_dataset):
    """Test successful addition using feature names and attributes provided as lists."""
    features = [1, 2]
    target = 1
    samplet_id = 'id_b'
    attr_names = ['color', 'size']
    attr_values = ['red', 5]

    # Note: relies on the mocked self.add_attr in TestableDataset
    clean_dataset.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)

    # We check if the process completed without raising exceptions
    assert clean_dataset._num_features == 2


def test_add_samplet_success_with_attributes_single_string_input(clean_dataset):
    """Test successful addition using a single string for attribute name and a single value."""
    features = [1, 2]
    target = 1
    samplet_id = 'id_c'
    attr_names = 'weight'
    attr_values = 5.5

    # Note: relies on the mocked self.add_attr in TestableDataset
    clean_dataset.add_samplet(samplet_id, features, target, attr_names=attr_names, attr_values=attr_values)

    # We check if the process completed without raising exceptions
    assert clean_dataset._num_features == 2


# --- Error Handling Tests (ValueError) ---

def test_add_samplet_id_conflict_raises_value_error(pre_populated_dataset):
    """Test that adding an existing ID without overwrite=True raises ValueError."""
    # 'id_1' already exists
    with pytest.raises(ValueError) as excinfo:
        pre_populated_dataset.add_samplet('id_1', [3.0, 4.0], 2)
    
    assert "id_1 already exists in this dataset!" in str(excinfo.value)

def test_add_samplet_id_conflict_allows_overwrite(pre_populated_dataset):
    """Test that adding an existing ID with overwrite=True succeeds."""
    original_features = pre_populated_dataset._data['id_1']
    new_features = [3.0, 4.0]
    
    # This should succeed and overwrite the features
    pre_populated_dataset.add_samplet('id_1', new_features, 2, overwrite=True)
    
    assert pre_populated_dataset._data['id_1'].tolist() == [3.0, 4.0]
    assert pre_populated_dataset._targets['id_1'] == 2


def test_add_samplet_dimensionality_mismatch_raises_value_error(pre_populated_dataset):
    """Test that a new samplet with different feature dimensionality raises ValueError."""
    # Pre-populated dataset has 2 features. We try to add 3.
    with pytest.raises(ValueError) as excinfo:
        # Note: The actual implementation calls _check_features and _check_feature_names
        # which are mocked here. In a real implementation, this check would fail 
        # because nfeats (3) != pre_populated_dataset._num_features (2).
        # We rely on the internal checks to raise the exception type defined in the docstring.
        pre_populated_dataset.add_samplet('new_id', [1, 2, 3], 5) 
    
    # Although the specific message might be implementation-dependent, 
    # the constraint (dimensionality mismatch) is what triggers the raise.
    # Given the provided docstring, we expect a ValueError.
    assert "does not match the current" in str(excinfo.value)


def test_add_samplet_feature_names_mismatch_raises_value_error(pre_populated_dataset):
    """Test that providing feature names that do not match existing features raises ValueError."""
    # Pre-populated dataset has 2 features. We provide 3 names.
    # This relies on _check_feature_names.
    with pytest.raises(ValueError) as excinfo:
        pre_populated_dataset.add_samplet('new_id', [1, 2], 5, feature_names=['a', 'b', 'c'])
    
    assert "do not match existing names" in str(excinfo.value)


def test_add_samplet_attribute_list_length_mismatch_raises_value_error(clean_dataset):
    """Test that when attributes are provided as lists, they must be of equal length."""
    features = [1, 2]
    target = 1
    samplet_id = 'id_bad_attr'
    
    # attr_names (2 elements) vs attr_values (1 element)
    with pytest.raises(ValueError) as excinfo:
        clean_dataset.add_samplet(samplet_id, features, target, 
                                  attr_names=['a', 'b'], 
                                  attr_values=[1])
    
    assert "attr_values also must be a list of same" in str(excinfo.value)
