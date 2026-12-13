import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys, getUsedWafTaskKeys, _usedWafTaskKeys

@pytest.fixture
def fresh_state():
    """
    Ensure the internal set of used task keys is cleared before each test.
    Yields the function reference for the test to use.
    """
    _usedWafTaskKeys.clear()
    yield registerUsedWafTaskKeys

def test_register_used_waf_task_keys_basic_addition(fresh_state):
    """Test that new keys are correctly added to the internal set."""
    keys_to_add = ['task_a', 'task_b']
    
    # Pre-check
    assert getUsedWafTaskKeys() == set()
    
    fresh_state(keys_to_add)
    
    # Post-check
    expected = set(['task_a', 'task_b'])
    assert getUsedWafTaskKeys() == expected
    assert len(getUsedWafTaskKeys()) == 2

def test_register_used_waf_task_keys_handles_duplicates(fresh_state):
    """Test that registering keys that already exist does not change the set size."""
    
    # Initialize state with some keys
    initial_keys = ['t1', 't2']
    fresh_state(initial_keys)
    
    # Keys to add include duplicates and new items
    keys_with_duplicates = ['t1', 't3', 't2']
    
    fresh_state(keys_with_duplicates)
    
    # The set should now contain 't1', 't2', and 't3'
    expected = set(['t1', 't2', 't3'])
    assert getUsedWafTaskKeys() == expected
    assert len(getUsedWafTaskKeys()) == 3

def test_register_used_waf_task_keys_with_empty_input(fresh_state):
    """Test that calling the function with an empty list does not change the state."""
    
    # Initialize state
    initial_keys = ['a', 'b']
    fresh_state(initial_keys)
    
    # State before call
    initial_state = set(initial_keys)
    
    # Perform the action
    fresh_state([])
    
    # Check that the state is unchanged
    assert getUsedWafTaskKeys() == initial_state
    assert len(getUsedWafTaskKeys()) == 2

def test_register_used_waf_task_keys_cumulative_addition(fresh_state):
    """Test that subsequent calls correctly append new keys to the existing state."""
    
    # First registration
    fresh_state(['first_task'])
    assert len(getUsedWafTaskKeys()) == 1
    
    # Second registration (adding a new key and a duplicate)
    fresh_state(['second_task', 'first_task'])
    
    # Check the final state
    expected = set(['first_task', 'second_task'])
    assert getUsedWafTaskKeys() == expected
    assert len(getUsedWafTaskKeys()) == 2
