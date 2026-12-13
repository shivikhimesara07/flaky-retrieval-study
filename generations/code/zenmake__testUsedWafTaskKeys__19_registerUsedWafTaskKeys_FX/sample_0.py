import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys
from zenmake.zm.waf.assist import _usedWafTaskKeys

# Define a fixture to ensure a clean slate before each test
@pytest.fixture(autouse=True)
def cleanup_state():
    """Clears _usedWafTaskKeys before and after every test."""
    # Ensure the global set is empty at the start of the test
    _usedWafTaskKeys.clear()
    yield
    # Ensure the global set is empty after the test finishes
    _usedWafTaskKeys.clear()

def test_register_used_waf_task_keys_adds_new_keys():
    """Tests that new keys are correctly added to the used keys set."""
    keys_to_register = ['t1', 't2', 't3']
    
    registerUsedWafTaskKeys(keys_to_register)
    
    expected_keys = set(keys_to_register)
    assert _usedWafTaskKeys == expected_keys

def test_register_used_waf_task_keys_handles_existing_keys():
    """Tests that registering keys already present does not change the set."""
    # Pre-load some keys
    _usedWafTaskKeys.add('t_existing_1')
    _usedWafTaskKeys.add('t_existing_2')
    
    new_keys = ['t_existing_1', 't_new_1']
    
    registerUsedWafTaskKeys(new_keys)
    
    expected_keys = {'t_existing_1', 't_existing_2', 't_new_1'}
    assert _usedWafTaskKeys == expected_keys
    assert len(_usedWafTaskKeys) == 3

def test_register_used_waf_task_keys_handles_empty_input():
    """Tests that registering an empty list or set does not change the state."""
    # Set an initial state
    _usedWafTaskKeys.add('t_start')
    
    # Test with an empty list
    registerUsedWafTaskKeys([])
    assert _usedWafTaskKeys == {'t_start'}
    
    # Test with an empty set
    registerUsedWafTaskKeys(set())
    assert _usedWafTaskKeys == {'t_start'}

def test_register_used_waf_task_keys_handles_mixed_types():
    """Tests that the function correctly handles different types of keys (e.g., strings and numbers)."""
    keys_to_register = ['t1', 123, True]
    
    registerUsedWafTaskKeys(keys_to_register)
    
    expected_keys = {'t1', 123, True}
    assert _usedWafTaskKeys == expected_keys
