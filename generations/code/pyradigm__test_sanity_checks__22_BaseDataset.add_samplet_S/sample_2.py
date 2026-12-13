import numpy as np
import pytest
from unittest.mock import MagicMock, patch
from pyradigm.base import BaseDataset

# --- Fixtures and Helpers ---

@pytest.fixture
def base_dataset():
    """Provides a fresh, minimal BaseDataset instance for testing."""
    ds = BaseDataset()
    # Initialize internal state for testing ID checks
    ds._data = {}
    ds._targets = {}
    ds._feature_names = None
    return ds

@pytest.fixture
def sample_data():
    """Provides standard feature data."""
    return np.array([1.0, 2.0, 3.0])

@pytest.fixture
def existing_sample_id():
    """A valid existing ID."""
    return "sample_A"

# --- Tests ---

def test_add_samplet_successful_basic_addition(base_dataset, sample_data):
    """Test successful addition of features and target."""
    samplet_id = "sample_B"
    target = 5
    
    # We must mock the internal checks for this test to succeed, 
    # as we don't have the full implementation of _check_id, etc.
    # We assume they pass if we don't raise.
    with patch.object(base_dataset, '_check_id', return_value=samplet_id):
        base_dataset.add_samplet(
            samplet_id=samplet_id,
            features=sample_data,
            target=target
        )

    # Assertions on state change
    assert samplet_id in base_dataset._data
    assert base_dataset._data[samplet_id].shape == (3,)
    assert base_dataset._targets[samplet_id] == target
    assert base_dataset._num_features is not None

def test_add_samplet_with_feature_names(base_dataset, sample_data):
    """Test successful addition when feature names are provided."""
    samplet_id = "sample_C"
    target = 1
    feature_names = ["f1", "f2", "f3"]

    with patch.object(base_dataset, '_check_id', return_value=samplet_id):
        base_dataset.add_samplet(
            samplet_id=samplet_id,
            features=sample_data,
            target=target,
            feature_names=feature_names
        )

    # Assertions on state change
    assert base_dataset._feature_names == feature_names

def test_add_samplet_successful_with_attributes_single_string(base_dataset, sample_data):
    """Test successful addition when target features and a single attribute are provided."""
    samplet_id = "sample_D"
    target = 1
    attr_name = "metadata"
    attr_value = "some_info"

    # Patch add_attr to prevent complex internal state checks
    with patch.object(base_dataset, 'add_attr') as mock_add_attr:
        with patch.object(base_dataset, '_check_id', return_value=samplet_id):
            base_dataset.add_samplet(
                samplet_id=samplet_id,
                features=sample_data,
                target=target,
                attr_names=attr_name,
                attr_values=attr_value
            )
        
        # Ensure add_attr was called correctly
        mock_add_attr.assert_called_once_with(attr_name, samplet_id, attr_value)

def test_add_samplet_successful_with_attributes_multiple_lists(base_dataset, sample_data):
    """Test successful addition when multiple attributes are provided as lists."""
    samplet_id = "sample_E"
    target = 1
    attr_names = ["attr1", "attr2"]
    attr_values = [10, "test"]

    # Patch add_attr
    with patch.object(base_dataset, 'add_attr') as mock_add_attr:
        with patch.object(base_dataset, '_check_id', return_value=samplet_id):
            base_dataset.add_samplet(
                samplet_id=samplet_id,
                features=sample_data,
                target=target,
                attr_names=attr_names,
                attr_values=attr_values
            )
        
        # Ensure add_attr was called for both attributes
        assert mock_add_attr.call_count == 2
        mock_add_attr.assert_any_call("attr1", samplet_id, 10)
        mock_add_attr.assert_any_call("attr2", samplet_id, "test")


# --- Overwrite Tests ---

def test_add_samplet_id_conflict_no_overwrite(base_dataset, existing_sample_id, sample_data):
    """Test that adding an existing ID fails when overwrite=False (default)."""
    # Setup: Pre-populate the dataset with the ID
    base_dataset._data = {existing_sample_id: sample_data}
    base_dataset._targets = {existing_sample_id: 1}
    
    with pytest.raises(ValueError, match=f'{existing_sample_id} already exists'):
        base_dataset.add_samplet(
            samplet_id=existing_sample_id,
            features=sample_data,
            target=2,
            overwrite=False
        )

def test_add_samplet_id_conflict_with_overwrite(base_dataset, existing_sample_id, sample_data):
    """Test that adding an existing ID succeeds when overwrite=True."""
    # Setup: Pre-populate the dataset with the ID
    original_data = np.array([1.0, 2.0])
    new_data = np.array([3.0, 4.0])
    base_dataset._data = {existing_sample_id: original_data}
    base_dataset._targets = {existing_sample_id: 1}

    # Execute the function
    base_dataset.add_samplet(
        samplet_id=existing_sample_id,
        features=new_data,
        target=2,
        overwrite=True
    )

    # Assert the data was updated
    assert base_dataset._targets[existing_sample_id] == 2
    assert np.array_equal(base_dataset._data[existing_sample_id], new_data)


# --- Feature and Dimensionality Tests ---

def test_add_samplet_feature_dimensionality_mismatch(base_dataset, existing_sample_id):
    """Test failure when new features do not match the existing feature count."""
    # Setup: Assume one sample was added with 3 features
    base_dataset._data = {existing_sample_id: np.array([1.0, 2.0, 3.0])}
    base_dataset._num_features = 3

    # Attempt to add a sample with 2 features
    with pytest.raises(ValueError, match="dimensionality of the current samplet does not match the current"):
        base_dataset.add_samplet(
            samplet_id="sample_B",
            features=np.array([1.0, 2.0]), # Mismatch
            target=1
        )

def test_add_samplet_feature_names_length_mismatch(base_dataset, existing_sample_id):
    """Test failure when provided feature names do not match the number of features."""
    # Setup: Assume one sample was added with 3 features
    base_dataset._data = {existing_sample_id: np.array([1.0, 2.0, 3.0])}
    base_dataset._num_features = 3
    
    # Attempt to add with only 2 feature names
    with pytest.raises(ValueError, match="feature_names do not match existing names"):
        base_dataset.add_samplet(
            samplet_id="sample_B",
            features=np.array([1.0, 2.0, 3.0]),
            target=1,
            feature_names=["f1", "f2"] # Mismatch
        )


# --- Attribute Consistency Tests ---

def test_add_samplet_attribute_list_length_mismatch(base_dataset, sample_data):
    """Test failure when attr_names list and attr_values list have different lengths."""
    samplet_id = "sample_F"
    
    with pytest.raises(ValueError, match="attr_values also must be a list of same length"):
        base_dataset.add_samplet(
            samplet_id=samplet_id,
            features=sample_data,
            target=1,
            attr_names=["n1", "n2"],
            attr_values=[1] # Too short
        )

def test_add_samplet_attribute_values_not_iterable(base_dataset, sample_data):
    """Test failure when attr_names is a list, but attr_values is a scalar."""
    samplet_id = "sample_G"

    with pytest.raises(ValueError, match="attr_values also must be a list of same length"):
        base_dataset.add_samplet(
            samplet_id=samplet_id,
            features=sample_data,
            target=1,
            attr_names=["n1", "n2"],
            attr_values=5 # Not iterable
        )
