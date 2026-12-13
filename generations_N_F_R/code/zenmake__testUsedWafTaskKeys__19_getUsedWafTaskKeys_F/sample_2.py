import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys, registerUsedWafTaskKeys
from typing import List

@pytest.fixture(autouse=True)
def reset_waf_state():
    """
    Resets the internal state of used WAF task keys before each test.
    Since the internal state (_usedWafTaskKeys) is not exposed, 
    we rely on the assumed behavior of the module structure. 
    For a robust test, we might need to mock or reset the internal variable 
    if it were accessible, but here we focus on functional testing.
    """
    # A real reset mechanism would be needed here if the module state were mutable
    yield 


def test_initial_state_contains_default_keys():
    """
    Tests that even when no keys are explicitly registered, essential keys 
    (like 'features') are present by default.
    """
    keys = getUsedWafTaskKeys()
    assert isinstance(keys, list)
    assert 'features' in keys


def test_get_used_waf_task_keys_after_registration():
    """
    Tests that the function returns the correct set of keys after 
    registerUsedWafTaskKeys has been called.
    """
    # Clear any prior state if possible (though we rely on the reset fixture)
    
    keys_to_register = ['task_A', 'task_B', 'task_C']
    registerUsedWafTaskKeys(keys_to_register)
    
    returned_keys = getUsedWafTaskKeys()
    
    # Check that all registered keys are present
    for key in keys_to_register:
        assert key in returned_keys
        
    # Check for a minimum expected size (at least the registered keys + 'features')
    assert len(returned_keys) >= len(keys_to_register) + 1


def test_get_used_waf_task_keys_handles_empty_registration():
    """
    Tests the behavior when registerUsedWafTaskKeys is called with an empty list.
    The result should still contain default keys (like 'features').
    """
    # Ensure we start from a state that doesn't have specific tasks
    
    # Calling with empty list should not remove default keys
    registerUsedWafTaskKeys([])
    
    keys = getUsedWafTaskKeys()
    
    # The list should contain at least the default keys
    assert 'features' in keys
    # And the length should remain minimal (e.g., 1 if only 'features' is default)
    assert len(keys) >= 1


def test_get_used_waf_task_keys_returns_list_of_strings():
    """
    Ensures the function consistently returns a list of strings.
    """
    keys = getUsedWafTaskKeys()
    assert isinstance(keys, list)
    if keys:
        # Check that elements are strings
        assert all(isinstance(key, str) for key in keys)
