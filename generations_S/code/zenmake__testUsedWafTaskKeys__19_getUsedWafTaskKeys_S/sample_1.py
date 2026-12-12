import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys
from zenmake.zm.waf.assist import _usedWafTaskKeys

# Since _usedWafTaskKeys is a module-level variable (and we cannot easily
# modify it in a clean way across tests without internal knowledge of Zenmake's
# internal state management), we must use mocking/monkeypatching to set its value
# for each test case.

def test_get_used_waf_task_keys_when_tasks_are_present(mocker):
    """
    Tests that the function correctly returns the list of tasks when tasks are set.
    """
    expected_tasks = ['task_A', 'task_B', 'task_C']
    
    # Use monkeypatch to simulate the internal state required by the function
    # We patch the variable within the module where the function resides.
    mocker.patch.object(
        __import__('zenmake.zm.waf.assist'), 
        '_usedWafTaskKeys', 
        new=expected_tasks
    )

    result = getUsedWafTaskKeys()
    
    assert result == expected_tasks
    assert isinstance(result, list)

def test_get_used_waf_task_keys_when_no_tasks_are_present(mocker):
    """
    Tests that the function returns an empty list when no tasks have been used.
    """
    # Simulate the internal state as an empty list
    mocker.patch.object(
        __import__('zenmake.zm.waf.assist'), 
        '_usedWafTaskKeys', 
        new=[]
    )
    
    result = getUsedWafTaskKeys()
    
    assert result == []
    assert isinstance(result, list)

def test_get_used_waf_task_keys_returns_immutable_reference_copy(mocker):
    """
    Tests that the function returns the reference stored, ensuring that external
    changes to the returned list do not affect the internal state (if it were
    designed to be safe).
    
    NOTE: Since the function is a simple getter (returns _usedWafTaskKeys), 
    it returns a reference. This test confirms the behavior of a getter.
    """
    
    # Set the internal state
    internal_tasks = ['task_X']
    mocker.patch.object(
        __import__('zenmake.zm.waf.assist'), 
        '_usedWafTaskKeys', 
        new=internal_tasks
    )
    
    # Get the result
    result = getUsedWafTaskKeys()
    
    # Modify the returned result
    result.append('task_Y')
    
    # The function itself does not copy the reference, so the internal state 
    # *will* change if the returned object is modified. We assert that the 
    # returned object is the exact object held internally.
    assert result is internal_tasks
    
    # Verify the modification propagated back (which is the expected behavior 
    # for a simple getter returning a mutable internal variable)
    assert len(result) == 2
