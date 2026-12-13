import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys
from zenmake.zm.waf.assist import _usedWafTaskKeys # Assuming direct access for testing state

# Define a helper function if we need to mock getUsedWafTaskKeys, 
# but since the function relies on the internal state, we will directly manipulate and check _usedWafTaskKeys.

def test_register_used_waf_task_keys_basic_registration():
    """Test that new keys are correctly added to the internal set."""
    # Setup: Ensure the set is clean before the test
    _usedWafTaskKeys.clear()

    new_keys = ['task_a', 'task_b']
    registerUsedWafTaskKeys(new_keys)

    expected_keys = {'task_a', 'task_b'}
    assert _usedWafTaskKeys == expected_keys

def test_register_used_waf_task_keys_with_existing_keys():
    """Test that duplicates are handled correctly (i.e., the set remains unique)."""
    # Setup: Pre-populate the set
    _usedWafTaskKeys.add('pre_existing_key')
    
    # Input contains a mix of existing and new keys
    mixed_keys = ['pre_existing_key', 'new_task_c', 'new_task_d']
    registerUsedWafTaskKeys(mixed_keys)

    expected_keys = {'pre_existing_key', 'new_task_c', 'new_task_d'}
    assert _usedWafTaskKeys == expected_keys

def test_register_used_waf_task_keys_empty_input():
    """Test that calling the function with an empty list does not change the state."""
    # Setup: Pre-populate the set
    initial_keys = {'t1', 't2'}
    _usedWafTaskKeys.clear()
    _usedWafTaskKeys.update(initial_keys)

    # Action: Pass an empty list
    registerUsedWafTaskKeys([])

    # Assertion: The state should remain unchanged
    assert _usedWafTaskKeys == initial_keys

def test_register_used_waf_task_keys_with_other_iterables():
    """Test that the function handles inputs that are not lists (e.g., tuples)."""
    # Setup: Start clean
    _usedWafTaskKeys.clear()

    # Action: Use a tuple input
    task_tuple = ('t3', 't4', 't5')
    registerUsedWafTaskKeys(task_tuple)

    expected_keys = {'t3', 't4', 't5'}
    assert _usedWafTaskKeys == expected_keys
