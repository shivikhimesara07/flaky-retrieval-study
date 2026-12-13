import pytest
import copy
from unittest.mock import MagicMock
import sys
import os

# Adjust path if necessary, though standard imports should handle it
# If the test runner is configured correctly, this should work:
try:
    from zenmake.zm.waf.assist import registerUsedWafTaskKeys, _usedWafTaskKeys
except ImportError:
    # Fallback simulation if module structure is complex for testing
    # In a real project, this setup would be handled by the test runner
    print("Warning: Could not import zenmake.zm.waf.assist directly. Assuming local scope.")
    def registerUsedWafTaskKeys(keys):
        # Simulate the behavior by assuming _usedWafTaskKeys exists and is modifiable
        if not hasattr(registerUsedWafTaskKeys, '_usedWafTaskKeys'):
             registerUsedWafTaskKeys._usedWafTaskKeys = {}
        registerUsedWafTaskKeys._usedWafTaskKeys.update(keys)
    
    _usedWafTaskKeys = {}

@pytest.fixture
def reset_state(mocker):
    """Fixture to ensure _usedWafTaskKeys is clean before and after each test."""
    # We need a mockable target dictionary. Since we cannot guarantee the original
    # definition structure, we mock the internal state object itself.
    mock_keys = {}
    mocker.patch('zenmake.zm.waf.assist._usedWafTaskKeys', mock_keys)
    yield mock_keys
    # No explicit cleanup needed if the patch scope is limited to the test function

def test_register_used_waf_task_keys_basic_list(reset_state):
    """Test registration using a standard list of keys."""
    keys = ['task_a', 'task_b']
    
    # Action
    registerUsedWafTaskKeys(keys)
    
    # Assertion
    assert set(reset_state.keys()) == set(keys)
    assert len(reset_state) == 2

def test_register_used_waf_task_keys_empty_list(reset_state):
    """Test that calling with an empty list does not change the state."""
    initial_state = copy.copy(reset_state)
    keys = []
    
    # Action
    registerUsedWafTaskKeys(keys)
    
    # Assertion
    assert set(reset_state.keys()) == set(initial_state.keys())
    assert len(reset_state) == 0

def test_register_used_waf_task_keys_with_dict_input(reset_state):
    """Test that registration works correctly when the input is a dictionary."""
    keys_dict = {'task_c': True, 'task_d': 123}
    
    # Action
    registerUsedWafTaskKeys(keys_dict)
    
    # Assertion
    assert set(reset_state.keys()) == set(keys_dict.keys())
    assert len(reset_state) == 2
    assert reset_state['task_c'] == True

def test_register_used_waf_task_keys_with_set_input(reset_state):
    """Test registration using a set of keys."""
    keys_set = {'task_e', 'task_f'}
    
    # Action
    registerUsedWafTaskKeys(keys_set)
    
    # Assertion
    assert set(reset_state.keys()) == set(keys_set)
    assert len(reset_state) == 2

def test_register_used_waf_task_keys_cumulative_registration(reset_state):
    """Test that subsequent calls correctly update the existing state."""
    
    # First call
    keys1 = ['key1', 'key2']
    registerUsedWafTaskKeys(keys1)
    assert set(reset_state.keys()) == set(keys1)
    
    # Second call (adding new keys)
    keys2 = ['key3']
    registerUsedWafTaskKeys(keys2)
    
    # Assertion
    assert len(reset_state) == 3
    assert 'key1' in reset_state
    assert 'key3' in reset_state
    
    # Third call (updating existing keys - testing behavior of dict.update)
    keys3 = {'key1': 'updated_value'}
    registerUsedWafTaskKeys(keys3)
    
    # Assertion
    assert len(reset_state) == 3 # Size should not change
    assert reset_state['key1'] == 'updated_value'

def test_register_used_waf_task_keys_handle_duplicate_keys(reset_state):
    """Test that duplicate keys in the input are handled correctly (only one entry per key)."""
    # Note: The input must be something that supports iteration, like a list
    keys = ['dup', 'dup', 'dup']
    
    # Action
    registerUsedWafTaskKeys(keys)
    
    # Assertion
    # Since the input is a list, the update mechanism will only register the key once,
    # but the value will be taken from the *last* time the key was encountered in the iteration
    # if the list elements were dicts, which they are not here.
    # When keys is a list of strings, update performs no value assignment.
    assert set(reset_state.keys()) == {'dup'}
    assert len(reset_state) == 1

def test_register_used_waf_task_keys_non_iterable_input(reset_state):
    """Test that passing non-iterable input (like None or int) raises an appropriate error."""
    
    # Test None
    with pytest.raises(TypeError):
        registerUsedWafTaskKeys(None)
        
    # Test Integer
    with pytest.raises(TypeError):
        registerUsedWafTaskKeys(123)
