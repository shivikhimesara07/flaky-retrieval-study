import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys, registerUsedWafTaskKeys, _usedWafTaskKeys

# Define a baseline state for consistent testing
BASELINE_KEYS = {'features'}

@pytest.fixture(autouse=True)
def reset_state():
    """Fixture to ensure the internal state is reset before every test."""
    # Clear the state to the baseline before running the test
    _usedWafTaskKeys.clear()
    _usedWafTaskKeys.update(BASELINE_KEYS)
    yield
    # Ensure the state is cleared after the test runs
    _usedWafTaskKeys.clear()
    _usedWafTaskKeys.update(BASELINE_KEYS)


def test_get_initial_used_waf_task_keys():
    """Tests that getUsedWafTaskKeys returns the predefined baseline set."""
    keys = set(getUsedWafTaskKeys())
    assert keys == BASELINE_KEYS


def test_get_used_waf_task_keys_after_registration():
    """Tests that newly registered keys are included in the returned set."""
    new_keys = ['t1', 't2']
    
    # Action
    registerUsedWafTaskKeys(new_keys)
    
    # Assertion
    expected_keys = BASELINE_KEYS.union(set(new_keys))
    actual_keys = set(getUsedWafTaskKeys())
    
    assert actual_keys == expected_keys


def test_get_used_waf_task_keys_persists_multiple_registrations():
    """Tests that keys registered in separate calls remain in the set."""
    
    # Registration 1
    keys_1 = ['t1', 't2']
    registerUsedWafTaskKeys(keys_1)
    
    # Check state after R1
    keys_after_r1 = set(getUsedWafTaskKeys())
    assert keys_after_r1 == BASELINE_KEYS.union(set(keys_1))
    
    # Registration 2
    keys_2 = ['t3', 't4']
    registerUsedWafTaskKeys(keys_2)
    
    # Check state after R2
    expected_keys = BASELINE_KEYS.union(set(keys_1)).union(set(keys_2))
    actual_keys = set(getUsedWafTaskKeys())
    
    assert actual_keys == expected_keys


def test_get_used_waf_task_keys_handles_duplicate_registrations():
    """Tests that registering the same keys multiple times does not change the result."""
    
    keys_to_register = ['d1', 'd2']
    
    # Register once
    registerUsedWafTaskKeys(keys_to_register)
    initial_state = set(getUsedWafTaskKeys())
    
    # Register again
    registerUsedWafTaskKeys(keys_to_register)
    final_state = set(getUsedWafTaskKeys())
    
    # Assertion: The state should be identical
    assert initial_state == final_state
