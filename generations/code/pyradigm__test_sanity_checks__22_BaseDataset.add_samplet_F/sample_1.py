import pytest
import numpy as np
from unittest.mock import MagicMock, patch, call
from abc import ABC
from pyradigm.base import BaseDataset, InvalidFeatureNamesException, \
    EmptyFeatureSetException, PyradigmException
from collections.abc import Iterable

# --- Helper classes for testing ---
# We need a concrete implementation of BaseDataset to test its methods.
class TestableBaseDataset(BaseDataset):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize required internal storage structure for testing
        self._data = {}
        self._targets = {}
        self._feature_names = None
        self._num_features = 0

    # Mocking required private methods called by add_samplet
    def _check_id(self, samplet_id):
        # Simple mock: assume ID check passes unless we explicitly test ID collision
        return samplet_id

    def _check_features(self, features):
        # Simple mock: assume feature check passes
        if not isinstance(features, np.ndarray) and not isinstance(features, list):
             raise TypeError("Mock failed check")
        return features

    def _check_target(self, target):
        # Simple mock: assume target check passes
        if isinstance(target, (int, str)):
            return target
        raise TypeError("Mock failed check")

    def _check_feature_names(self, feature_names, nfeats):
        if feature_names is None:
            return None
        if len(feature_names) != nfeats:
            raise InvalidFeatureNamesException("Feature names length mismatch.")
        return feature_names

    def add_attr(self, name, samplet_id, value):
        # Simple mock implementation for attribute storage
        if not hasattr(self, '_attributes'):
            self._attributes = {}
        if samplet_id not in self._attributes:
            self._attributes[samplet_id] = {}
        self._attributes[samplet_id][name] = value
        # Do nothing else, just ensure it runs without error

# --- Fixtures ---

@pytest.fixture
def dataset():
    """Fixture for a clean TestableBaseDataset instance."""
    return TestableBaseDataset(dtype=np.float32)

@pytest.fixture
def sample_data():
    """Fixture for features and target used in successful additions."""
    features = np.random.rand(5)
    target = 1
    return features, target

# --- Tests ---

def test_add_samplet_success_basic(dataset, sample_data):
    """Test successful addition of a samplet with minimal inputs."""
    features, target = sample_data
    samplet_id = 'test_id_1'

    dataset.add_samplet(samplet_id, features, target)

    # Assertions checking internal state after addition
    assert samplet_id in dataset._data
    assert dataset._data[samplet_id].shape == (5,) # Assuming features was a 1D array
    assert dataset._targets[samplet_id] == target
    assert dataset._num_features == 5

def test_add_samplet_success_with_feature_names(dataset, sample_data):
    """Test successful addition when feature names are provided."""
    features, target = sample_data
    samplet_id = 'test_id_2'
    feature_names = ['F1', 'F2', 'F3', 'F4', 'F5']

    dataset.add_samplet(samplet_id, features, target, feature_names=feature_names)

    # Assert the names were stored
    assert dataset._feature_names == feature_names
    assert dataset._num_features == 5

def test_add_samplet_success_with_attributes_string(dataset, sample_data):
    """Test successful addition using a single string for attribute names."""
    features, target = sample_data
    samplet_id = 'test_id_3'
    attr_value = 'some_value'

    dataset.add_samplet(
        samplet_id, features, target,
        attr_names='some_attr',
        attr_values=attr_value
    )

    # Check if the attribute was added correctly
    assert 'some_attr' in dataset._attributes[samplet_id]
    assert dataset._attributes[samplet_id]['some_attr'] == 'some_value'

def test_add_samplet_success_with_attributes_list(dataset, sample_data):
    """Test successful addition when attribute names and values are lists."""
    features, target = sample_data
    samplet_id = 'test_id_4'
    attr_names = ['A1', 'A2']
    attr_values = [10, 'two']

    dataset.add_samplet(
        samplet_id, features, target,
        attr_names=attr_names,
        attr_values=attr_values
    )

    # Check if the attributes were added correctly
    assert 'A1' in dataset._attributes[samplet_id]
    assert dataset._attributes[samplet_id]['A1'] == 10
    assert dataset._attributes[samplet_id]['A2'] == 'two'

# --- Failure Tests (Precondition Checks) ---

def test_add_samplet_raises_valueerror_on_id_collision_no_overwrite(dataset, sample_data):
    """Test that adding a samplet with an existing ID fails if overwrite=False (default)."""
    features, target = sample_data
    samplet_id = 'collision_id'

    # 1. Add successfully the first time
    dataset.add_samplet(samplet_id, features, target)

    # 2. Attempt to add the second time without overwrite
    with pytest.raises(ValueError, match=r"\{\} already exists in this dataset!").callspec(samplet_id):
        dataset.add_samplet(samplet_id, features, target)

def test_add_samplet_success_on_id_collision_with_overwrite(dataset, sample_data):
    """Test that adding a samplet with an existing ID succeeds if overwrite=True."""
    features1, target1 = sample_data
    features2 = np.random.rand(5) # Different features
    target2 = 2
    samplet_id = 'overwrite_id'

    # 1. Add successfully the first time
    dataset.add_samplet(samplet_id, features1, target1)
    
    # Check initial state
    assert dataset._targets[samplet_id] == target1

    # 2. Attempt to add the second time with overwrite=True
    dataset.add_samplet(samplet_id, features2, target2, overwrite=True)

    # Check final state (should reflect the second call)
    assert dataset._targets[samplet_id] == target2
    assert dataset._data[samplet_id].shape == (5,) # Features were replaced

# --- Failure Tests (Internal Validation Mocks) ---

@patch('pyradigm.base.TestableBaseDataset._check_features')
def test_add_samplet_raises_error_on_feature_check_failure(mock_check_features, dataset, sample_data):
    """Test that features validation failing raises an expected error."""
    features, target = sample_data
    
    # Configure the mock to raise a generic TypeError
    mock_check_features.side_effect = TypeError("Invalid features provided.")

    with pytest.raises(TypeError, match="Invalid features provided."):
        dataset.add_samplet('bad_feat_id', features, target)

@patch('pyradigm.base.TestableBaseDataset._check_target')
def test_add_samplet_raises_error_on_target_check_failure(mock_check_target, dataset, sample_data):
    """Test that target validation failing raises an expected error."""
    features, target = sample_data
    
    # Configure the mock to raise a generic TypeError
    mock_check_target.side_effect = TypeError("Invalid target provided.")

    with pytest.raises(TypeError, match="Invalid target provided."):
        dataset.add_samplet('bad_target_id', features, target)

@patch('pyradigm.base.TestableBaseDataset._check_feature_names')
def test_add_samplet_raises_exception_on_feature_name_mismatch(mock_check_features, dataset, sample_data):
    """Test that feature name validation failing raises InvalidFeatureNamesException."""
    features, target = sample_data
    
    # Configure the mock to raise the specific InvalidFeatureNamesException
    mock_check_features.side_effect = InvalidFeatureNamesException("Names do not match size.")

    with pytest.raises(InvalidFeatureNamesException, match="Names do not match size."):
        dataset.add_samplet('bad_names_id', features, target, feature_names=['a', 'b'])
