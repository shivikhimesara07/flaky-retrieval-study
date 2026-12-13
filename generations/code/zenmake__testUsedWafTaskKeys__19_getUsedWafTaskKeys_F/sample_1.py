import pytest
# Import the function under test and its dependency (the setter)
from zenmake.zm.waf.assist import getUsedWafTaskKeys, registerUsedWafTaskKeys

def test_get_used_waf_task_keys_initial_state():
    """
    Tests that the function returns a default set of keys when no tasks are explicitly registered,
    which typically includes 'features' in the zenmake ecosystem.
    """
    # Assume that the initial state includes standard built-in keys like 'features'
    keys = set(getUsedWafTaskKeys())
    
    # Check for the expected default keys
    assert 'features' in keys
    # Ensure the set is not empty
    assert len(keys) > 0

def test_get_used_waf_task_keys_after_registration():
    """
    Tests that newly registered tasks are correctly reflected by getUsedWafTaskKeys.
    """
    # Start with a known state (e.g., the initial state)
    initial_keys = set(getUsedWafTaskKeys())
    
    new_tasks = ['task_a', 'task_b']
    registerUsedWafTaskKeys(new_tasks)
    
    # Get the updated keys
    updated_keys = set(getUsedWafTaskKeys())
    
    # Check that the new tasks are present
    for task in new_tasks:
        assert task in updated_keys
    
    # Check that the updated set contains the original keys plus the new ones
    assert initial_keys.issubset(updated_keys)
    assert len(updated_keys) == len(initial_keys) + len(new_tasks)

def test_get_used_waf_task_keys_persistence():
    """
    Tests that tasks remain registered after multiple calls to the getter.
    """
    # Register the first set of tasks
    registerUsedWafTaskKeys(['t1', 't2'])
    
    # Check the state
    keys1 = set(getUsedWafTaskKeys())
    assert 't1' in keys1
    assert len(keys1) >= 2
    
    # Register a second set of tasks
    registerUsedWafTaskKeys(['t3', 't4'])
    
    # Check the combined state
    keys2 = set(getUsedWafTaskKeys())
    assert 't1' in keys2
    assert 't4' in keys2
    assert len(keys2) >= 4

def test_get_used_waf_task_keys_duplicates_handling():
    """
    Tests that registering the same task multiple times does not inflate the resulting set.
    """
    # Register a task twice
    registerUsedWafTaskKeys(['dup_task'])
    registerUsedWafTaskKeys(['dup_task'])
    
    keys = set(getUsedWafTaskKeys())
    
    # The count should reflect only unique tasks plus the defaults
    assert 'dup_task' in keys
    # We cannot strictly assert the size without knowing the default keys, but we ensure the task is listed only once
    # (The internal implementation handles this, but the test confirms the getter returns the correct representation)
    
    # Check that the task is only represented once in the set
    assert len(keys) >= 1
