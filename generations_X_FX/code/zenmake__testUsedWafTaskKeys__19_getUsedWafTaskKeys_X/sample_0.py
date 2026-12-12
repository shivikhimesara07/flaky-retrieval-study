import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys, registerUsedWafTaskKeys, _usedWafTaskKeys

@pytest.fixture(autouse=True)
def reset_state():
    """Ensures the internal state is clean before each test."""
    # Assuming _usedWafTaskKeys is mutable (list or set) and can be reset
    # If it's a list, we clear it. If it's a set, we clear it.
    if isinstance(_usedWafTaskKeys, list):
        _usedWafTaskKeys.clear()
    elif isinstance(_usedWafTaskKeys, set):
        _usedWafTaskKeys.clear()
    
    yield

def test_get_used_waf_task_keys_initial_state():
    """Tests that the function returns an empty state when no tasks are registered."""
    keys = getUsedWafTaskKeys()
    # Assuming the default state is an empty collection
    assert keys == [] or keys == set() 

def test_get_used_waf_task_keys_after_registration():
    """Tests that registered tasks are correctly returned."""
    tasks = ['t1', 't2', 't3']
    registerUsedWafTaskKeys(tasks)
    
    keys = getUsedWafTaskKeys()
    
    # Since the existing test implies a set-like comparison, we treat the output as a set for assertion
    assert set(keys) == set(tasks)

def test_get_used_waf_task_keys_with_existing_features():
    """Tests the behavior when tasks are registered alongside existing features (like 'features')."""
    # Mimicking the structure of the existing test
    registerUsedWafTaskKeys(['features'])
    
    keys = getUsedWafTaskKeys()
    
    assert 'features' in keys

def test_get_used_waf_task_keys_updates_correctly():
    """Tests that subsequent registrations correctly append new keys."""
    
    # First registration
    registerUsedWafTaskKeys(['a', 'b'])
    initial_keys = set(getUsedWafTaskKeys())
    assert initial_keys == {'a', 'b'}
    
    # Second registration
    registerUsedWafTaskKeys(['c'])
    updated_keys = set(getUsedWafTaskKeys())
    
    assert updated_keys == {'a', 'b', 'c'}

def test_get_used_waf_task_keys_after_removal():
    """Tests that removing tasks via internal manipulation reflects in the returned keys."""
    
    # Setup: Register initial tasks
    registerUsedWafTaskKeys(['t1', 't2', 't3'])
    
    # Action: Manually remove a task
    task_to_remove = 't2'
    if task_to_remove in _usedWafTaskKeys:
        _usedWafTaskKeys.remove(task_to_remove)
    
    # Verification
    keys = getUsedWafTaskKeys()
    expected_keys = set(['t1', 't3'])
    assert set(keys) == expected_keys

def test_get_used_waf_task_keys_remains_stable_after_empty_removal():
    """Tests that removing all tasks results in an empty state."""
    
    # Setup
    registerUsedWafTaskKeys(['f1', 'f2'])
    assert len(getUsedWafTaskKeys()) == 2
    
    # Action: Remove all tasks
    for key in ['f1', 'f2']:
        if key in _usedWafTaskKeys:
            _usedWafTaskKeys.remove(key)
            
    # Verification
    keys = getUsedWafTaskKeys()
    assert len(keys) == 0
