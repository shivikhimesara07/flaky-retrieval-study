import pytest
import copy
from zenmake.zm.waf.assist import registerUsedWafTaskKeys, _usedWafTaskKeys

@pytest.fixture(autouse=True)
def reset_used_waf_task_keys():
    """Ensure the state is clean before each test."""
    # Reset the internal set to a known empty state
    _usedWafTaskKeys.clear()
    yield

def test_registerUsedWafTaskKeys_basic_addition():
    """Test that the keys are correctly added to the internal set."""
    keys_to_add = ['task_a', 'task_b']
    
    registerUsedWafTaskKeys(keys_to_add)
    
    expected_keys = set(keys_to_add)
    assert _usedWafTaskKeys == expected_keys

def test_registerUsedWafTaskKeys_handles_sets():
    """Test functionality when the input is already a set."""
    keys_to_add = {'task_x', 'task_y', 'task_z'}
    
    registerUsedWafTaskKeys(keys_to_add)
    
    expected_keys = keys_to_add
    assert _usedWafTaskKeys == expected_keys

def test_registerUsedWafTaskKeys_handles_empty_input():
    """Test that calling the function with an empty list does not change the set."""
    registerUsedWafTaskKeys([])
    
    assert _usedWafTaskKeys == set()

def test_registerUsedWafTaskKeys_merging_behavior():
    """Test that subsequent calls correctly merge new keys without duplicates."""
    
    # First registration
    keys1 = ['t1', 't2']
    registerUsedWafTaskKeys(keys1)
    
    assert _usedWafTaskKeys == {'t1', 't2'}
    
    # Second registration, adding new items and re-adding old items
    keys2 = ['t3', 't1']
    registerUsedWafTaskKeys(keys2)
    
    expected_keys = {'t1', 't2', 't3'}
    assert _usedWafTaskKeys == expected_keys

def test_registerUsedWafTaskKeys_with_mixed_types_input():
    """
    Test behavior if the input iterable contains mixed types (though keys are usually strings).
    The `update` method handles this, adding whatever is provided.
    """
    # Note: While task keys should be strings, this tests the Python implementation robustness.
    keys_to_add = ['key_1', 123, True]
    
    registerUsedWafTaskKeys(keys_to_add)
    
    expected_keys = {'key_1', 123, True}
    assert _usedWafTaskKeys == expected_keys
