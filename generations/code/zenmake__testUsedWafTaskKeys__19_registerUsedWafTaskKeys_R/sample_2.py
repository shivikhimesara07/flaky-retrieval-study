import pytest
import sys
from copy import deepcopy
# We need to import the function and the underlying state container
from zenmake.zm.waf.assist import registerUsedWafTaskKeys, _usedWafTaskKeys

@pytest.fixture(autouse=True)
def reset_task_keys():
    """Ensure the global state is clean before each test."""
    # Reset the internal set to an empty set before each test execution
    _usedWafTaskKeys.clear()
    yield

def test_register_used_waf_task_keys_basic_registration():
    """
    Test that the function correctly registers a list of keys when the set is empty.
    """
    keys_to_register = ['feature_a', 'feature_b']
    
    # Pre-condition check (ensured by fixture)
    assert not _usedWafTaskKeys

    # Action
    registerUsedWafTaskKeys(keys_to_register)

    # Post-condition checks
    assert len(_usedWafTaskKeys) == 2
    assert _usedWafTaskKeys == {'feature_a', 'feature_b'}


def test_register_used_waf_task_keys_overlapping_registration():
    """
    Test that the function correctly handles overlaps (set semantics)
    when some keys already exist.
    """
    # Set initial state manually
    _usedWafTaskKeys.add('common_feature')
    _usedWafTaskKeys.add('existing_feature')
    
    # Keys to add, including one overlap
    new_keys = ['existing_feature', 'new_feature_c']
    
    # Action
    registerUsedWafTaskKeys(new_keys)
    
    # Expected state: 3 unique items
    assert len(_usedWafTaskKeys) == 3
    assert 'common_feature' in _usedWafTaskKeys
    assert 'existing_feature' in _usedWafTaskKeys
    assert 'new_feature_c' in _usedWafTaskKeys


def test_register_used_waf_task_keys_empty_input():
    """
    Test that passing an empty iterable does not change the existing state.
    """
    # Set initial state
    _usedWafTaskKeys.add('single_feature')
    
    # Get initial state for comparison
    initial_state = deepcopy(_usedWafTaskKeys)
    
    # Action (using both empty list and empty set)
    registerUsedWafTaskKeys([])
    registerUsedWafTaskKeys(set())
    
    # Post-condition checks
    assert len(_usedWafTaskKeys) == 1
    assert _usedWafTaskKeys == initial_state


def test_register_used_waf_task_keys_duplicate_keys():
    """
    Test that duplicate keys within the input iterable do not inflate the set.
    """
    # Set initial state
    _usedWafTaskKeys.add('a')
    
    # Keys to add (with duplicates)
    duplicate_keys = ['b', 'b', 'b']
    
    # Action
    registerUsedWafTaskKeys(duplicate_keys)
    
    # Post-condition checks
    assert len(_usedWafTaskKeys) == 2
    assert _usedWafTaskKeys == {'a', 'b'}
