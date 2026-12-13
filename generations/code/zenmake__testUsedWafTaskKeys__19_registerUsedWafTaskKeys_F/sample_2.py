import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys, _usedWafTaskKeys

@pytest.fixture(autouse=True)
def clean_state():
    """Ensure _usedWafTaskKeys is empty before each test."""
    _usedWafTaskKeys.clear()
    yield
    _usedWafTaskKeys.clear() # Clean up after the test

def test_register_used_waf_task_keys_basic_registration():
    """Test that the provided keys are correctly added to the set."""
    keys_to_register = ['task_a', 'task_b']
    
    registerUsedWafTaskKeys(keys_to_register)
    
    expected_keys = set(['task_a', 'task_b'])
    assert _usedWafTaskKeys == expected_keys
    assert len(_usedWafTaskKeys) == 2

def test_register_used_waf_task_keys_handles_empty_input():
    """Test that calling the function with an empty list does not change the state."""
    # Setup initial state
    initial_keys = {'initial_task'}
    _usedWafTaskKeys.update(initial_keys)
    
    # Execute
    registerUsedWafTaskKeys([])
    
    # Assert state remains unchanged
    assert _usedWafTaskKeys == initial_keys
    assert len(_usedWafTaskKeys) == 1

def test_register_used_waf_task_keys_appends_to_existing_keys():
    """Test that subsequent calls append new keys without overwriting existing ones."""
    # Setup initial state
    initial_keys = {'key1', 'key2'}
    _usedWafTaskKeys.update(initial_keys)

    # Execute with new keys
    new_keys = ['key3', 'key4']
    registerUsedWafTaskKeys(new_keys)
    
    expected_keys = {'key1', 'key2', 'key3', 'key4'}
    
    # Assert the set contains all expected keys
    assert _usedWafTaskKeys == expected_keys
    assert len(_usedWafTaskKeys) == 4

def test_register_used_waf_task_keys_handles_duplicates():
    """Test that duplicate keys are handled correctly (set properties ensure uniqueness)."""
    # Setup initial state
    initial_keys = {'dup_task'}
    _usedWafTaskKeys.update(initial_keys)

    # Execute with duplicates
    duplicate_keys = ['dup_task', 'new_task', 'dup_task']
    registerUsedWafTaskKeys(duplicate_keys)

    # Assert the resulting set is correct
    expected_keys = {'dup_task', 'new_task'}
    assert _usedWafTaskKeys == expected_keys
    assert len(_usedWafTaskKeys) == 2
