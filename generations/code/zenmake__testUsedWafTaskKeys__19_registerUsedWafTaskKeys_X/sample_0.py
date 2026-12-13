import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys, _usedWafTaskKeys, getUsedWafTaskKeys

@pytest.fixture(autouse=True)
def reset_used_waf_keys():
    """Ensure the internal state is clean before every test."""
    _usedWafTaskKeys.clear()
    yield
    _usedWafTaskKeys.clear()

def test_register_used_waf_task_keys_adds_new_keys():
    """Tests that registering keys adds them to the set."""
    keys_to_add = ['task_a', 'task_b']
    registerUsedWafTaskKeys(keys_to_add)
    
    expected_keys = set(keys_to_add)
    assert getUsedWafTaskKeys() == expected_keys

def test_register_used_waf_task_keys_handles_duplicates():
    """Tests that registering keys does not create duplicates if they already exist."""
    # Initial registration
    registerUsedWafTaskKeys(['task_1', 'task_2'])
    initial_keys = set(['task_1', 'task_2'])

    # Registering the same keys again
    registerUsedWafTaskKeys(['task_1', 'task_2'])
    
    # Check if the set size and content remain the same
    assert getUsedWafTaskKeys() == initial_keys
    assert len(getUsedWafTaskKeys()) == 2

def test_register_used_waf_task_keys_adds_to_existing_keys():
    """Tests that new keys are correctly added to the existing set."""
    # Initial state
    registerUsedWafTaskKeys(['old_task'])
    
    # Keys to add
    new_keys = ['new_task_a', 'new_task_b']
    registerUsedWafTaskKeys(new_keys)
    
    expected_keys = set(['old_task', 'new_task_a', 'new_task_b'])
    assert getUsedWafTaskKeys() == expected_keys
    assert len(getUsedWafTaskKeys()) == 3

def test_register_used_waf_task_keys_handles_empty_input():
    """Tests that registering an empty list or set does not change the state."""
    registerUsedWafTaskKeys(['initial_task'])
    initial_keys = getUsedWafTaskKeys()

    # Test empty list
    registerUsedWafTaskKeys([])
    assert getUsedWafTaskKeys() == initial_keys

    # Test empty set
    registerUsedWafTaskKeys(set())
    assert getUsedWafTaskKeys() == initial_keys

def test_register_used_waf_task_keys_handles_non_string_inputs():
    """Tests that the function handles non-string items gracefully (though WAF keys should be strings)."""
    registerUsedWafTaskKeys([1, 'key_2', None])
    
    expected_keys = {1, 'key_2', None}
    assert getUsedWafTaskKeys() == expected_keys
