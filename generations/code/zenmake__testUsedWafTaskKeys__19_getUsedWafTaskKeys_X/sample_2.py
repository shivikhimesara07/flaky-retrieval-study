import pytest
from zm.waf import assist
# We import the function explicitly as requested, although accessing it via 'assist' is also possible
from zenmake.zm.waf.assist import getUsedWafTaskKeys

def test_get_used_waf_task_keys_initial_state():
    """Tests that getUsedWafTaskKeys returns the default set of keys (e.g., 'features')."""
    keys = getUsedWafTaskKeys()
    # Based on the existing test, the set is expected to contain 'features' initially
    assert 'features' in keys
    assert isinstance(keys, set)

def test_get_used_waf_task_keys_after_registration():
    """Tests that registered keys are correctly returned by getUsedWafTaskKeys."""
    # Ensure state is clean before the test
    assist._usedWafTaskKeys.clear()

    tasks_to_register = ['taskA', 'taskB', 'taskC']
    assist.registerUsedWafTaskKeys(tasks_to_register)

    keys = getUsedWafTaskKeys()
    expected_keys = set(tasks_to_register)

    # The result should match exactly the registered tasks
    assert keys == expected_keys

def test_get_used_waf_task_keys_after_removal():
    """Tests that removing keys from the internal state updates the returned value."""
    # Setup: Manually set some keys
    assist._usedWafTaskKeys.update({'t1', 't2', 't3'})
    assert getUsedWafTaskKeys() == {'t1', 't2', 't3'}

    # Action: Remove one key
    key_to_remove = 't2'
    assist._usedWafTaskKeys.remove(key_to_remove)

    # Verification
    keys = getUsedWafTaskKeys()
    assert key_to_remove not in keys
    assert keys == {'t1', 't3'}

def test_get_used_waf_task_keys_empty_state():
    """Tests the behavior when the internal state is completely empty."""
    # Ensure state is clean
    assist._usedWafTaskKeys.clear()
    
    # Check the keys returned
    keys = getUsedWafTaskKeys()
    
    # If the system initializes with 'features', this test might fail if features is cleared.
    # We assume for this test that we are checking the state *after* clearing any initial defaults.
    # If 'features' is mandated to be always present, this test should assert 'features' is present.
    # Assuming we check the dynamically registered keys:
    assert keys == set()
