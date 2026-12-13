import pytest
from zm.waf.assist import getUsedWafTaskKeys, registerUsedWafTaskKeys

def test_getUsedWafTaskKeys_empty():
    """
    Test that the function returns an empty list/set when no tasks have been registered.
    """
    # Ensure state is clean before testing
    # Note: Although we don't have access to _usedWafTaskKeys directly,
    # the existing test implies registerUsedWafTaskKeys manages the state.
    # We assume that calling registerUsedWafTaskKeys with empty arguments
    # or running a clean test environment leaves the internal state empty.
    
    # A clean slate test relies on the state being initialized as empty.
    # If the global state starts empty, this test passes.
    keys = getUsedWafTaskKeys()
    assert isinstance(keys, list) or isinstance(keys, set)
    assert len(keys) == 0

def test_getUsedWafTaskKeys_with_known_tasks():
    """
    Test that the function returns the correct list of registered tasks.
    """
    expected_tasks = ['t1', 't2', 'features']
    
    # Register the tasks
    registerUsedWafTaskKeys(expected_tasks)
    
    # Retrieve and assert the result
    actual_tasks = getUsedWafTaskKeys()
    
    assert set(actual_tasks) == set(expected_tasks)
    assert len(actual_tasks) == len(expected_tasks)

def test_getUsedWafTaskKeys_after_modification():
    """
    Test that the returned list changes correctly when new tasks are registered.
    """
    # Setup initial state
    initial_tasks = ['task_a', 'task_b']
    registerUsedWafTaskKeys(initial_tasks)
    
    assert set(getUsedWafTaskKeys()) == set(initial_tasks)

    # Modify state
    new_tasks = ['task_c']
    registerUsedWafTaskKeys(new_tasks)
    
    # Since registerUsedWafTaskKeys usually appends/updates,
    # we expect both sets to be present (assuming it doesn't overwrite).
    # Based on the existing test (testUsedWafTaskKeys), it seems to accumulate.
    expected_combined = set(initial_tasks + new_tasks)
    actual_combined = set(getUsedWafTaskKeys())
    
    assert actual_combined == expected_combined

def test_getUsedWafTaskKeys_integration_with_set_check():
    """
    Test consistency by registering tasks and verifying subset/difference logic.
    (Mimicking logic from existing tests)
    """
    # Setup initial state
    initial_tasks = ['t1', 't2']
    registerUsedWafTaskKeys(initial_tasks)
    
    keys = getUsedWafTaskKeys()
    
    # Register more tasks
    new_tasks = ['t3', 't4']
    registerUsedWafTaskKeys(new_tasks)

    # Check that the difference between current tasks and the newly added tasks 
    # (if the function is designed to only report *previously* known keys) 
    # is consistent.
    # Note: Since we don't know the exact implementation details of the internal 
    # storage, we rely on the assumption that the internal storage tracks ALL used keys.
    
    # For this test, we verify that the total set of keys is correct.
    expected_total = set(['t1', 't2', 't3', 't4'])
    assert set(getUsedWafTaskKeys()) == expected_total
