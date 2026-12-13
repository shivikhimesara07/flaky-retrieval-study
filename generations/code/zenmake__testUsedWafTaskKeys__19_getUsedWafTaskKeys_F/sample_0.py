import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys, registerUsedWafTaskKeys

def test_initial_state_is_empty():
    """
    Test that getUsedWafTaskKeys returns an empty collection when no tasks have been registered.
    """
    # We rely on the fact that module state is initialized as empty before the first test.
    keys = getUsedWafTaskKeys()
    assert keys == set()
    assert len(keys) == 0

def test_registering_single_task_is_correct():
    """
    Test that a single registered task is correctly returned.
    """
    task = 'task_a'
    registerUsedWafTaskKeys([task])
    
    keys = getUsedWafTaskKeys()
    expected = {task}
    
    assert keys == expected
    assert len(keys) == 1

def test_registering_multiple_tasks_is_correct():
    """
    Test that multiple distinct tasks are correctly returned.
    """
    tasks = ['task_alpha', 'task_beta', 'task_gamma']
    registerUsedWafTaskKeys(tasks)
    
    keys = getUsedWafTaskKeys()
    expected = set(tasks)
    
    assert keys == expected
    assert len(keys) == 3

def test_tasks_are_idempotent_after_registration():
    """
    Test that registering the same tasks multiple times does not change the result
    (assuming the underlying implementation uses a set).
    """
    tasks = ['t1', 't2']
    
    # Register once
    registerUsedWafTaskKeys(tasks)
    keys1 = getUsedWafTaskKeys()
    assert keys1 == set(tasks)
    
    # Register again
    registerUsedWafTaskKeys(tasks)
    keys2 = getUsedWafTaskKeys()
    
    assert keys2 == set(tasks)
    assert keys1 == keys2

def test_registration_is_cumulative():
    """
    Test that subsequent calls to registerUsedWafTaskKeys correctly add to the existing tasks.
    """
    # Step 1: Register initial tasks
    registerUsedWafTaskKeys(['t_base'])
    assert getUsedWafTaskKeys() == {'t_base'}

    # Step 2: Register new tasks
    new_tasks = ['t_new1', 't_new2']
    registerUsedWafTaskKeys(new_tasks)
    
    # Step 3: Verify cumulative result
    expected_keys = {'t_base', 't_new1', 't_new2'}
    actual_keys = getUsedWafTaskKeys()
    
    assert actual_keys == expected_keys
    assert len(actual_keys) == 3

def test_registration_handles_empty_list_gracefully():
    """
    Test that calling registerUsedWafTaskKeys with an empty list does not cause errors
    and does not modify the state unnecessarily.
    """
    # Ensure a baseline state exists
    registerUsedWafTaskKeys(['t_initial'])
    
    # Call with empty list
    registerUsedWafTaskKeys([])
    
    # Verify the state remains unchanged
    expected = {'t_initial'}
    assert getUsedWafTaskKeys() == expected
