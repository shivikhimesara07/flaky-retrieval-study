import sys
import pytest
from unittest.mock import MagicMock
import zenmake.zm.waf.assist

# We need to manually define the global state for testing purposes,
# as it is not provided in the snippet, but the function relies on it.
# We will patch this state in the tests.
_usedWafTaskKeys = {} 

def registerUsedWafTaskKeys(keys):
    ''' Register used Waf task keys '''
    zenmake.zm.waf.assist._usedWafTaskKeys.update(keys)


@pytest.fixture
def empty_state_keys():
    """Fixture to ensure the global state is clean before each test."""
    # Reset the global dictionary used by the function under test
    zenmake.zm.waf.assist._usedWafTaskKeys.clear()
    return zenmake.zm.waf.assist._usedWafTaskKeys

def test_register_used_waf_task_keys_basic_addition(empty_state_keys):
    """Test that the keys are correctly added to the global registry."""
    keys_to_add = {'task_a': 1, 'task_b': 2}
    
    registerUsedWafTaskKeys(keys_to_add)
    
    assert len(empty_state_keys) == 2
    assert 'task_a' in empty_state_keys
    assert empty_state_keys['task_a'] == 1
    assert empty_state_keys['task_b'] == 2

def test_register_used_waf_task_keys_handling_duplicates(empty_state_keys):
    """Test that subsequent calls correctly update and maintain the combined state."""
    
    # First registration
    keys_1 = {'task_x': 1, 'task_y': 2}
    registerUsedWafTaskKeys(keys_1)
    
    # Second registration with overlapping keys and new keys
    keys_2 = {'task_x': 99, 'task_z': 3}
    registerUsedWafTaskKeys(keys_2)
    
    assert len(empty_state_keys) == 3 # x, y, z
    # Check if the values from the latest call (keys_2) overwrote the older ones
    assert empty_state_keys['task_x'] == 99
    assert empty_state_keys['task_y'] == 2
    assert empty_state_keys['task_z'] == 3

def test_register_used_waf_task_keys_empty_input(empty_state_keys):
    """Test that calling with an empty dictionary does not change the state."""
    
    # Initialize state with some keys
    initial_keys = {'task_initial': 1}
    registerUsedWafTaskKeys(initial_keys)
    assert len(empty_state_keys) == 1
    
    # Call with empty dict
    registerUsedWafTaskKeys({})
    
    # Check if the state size and content remain the same
    assert len(empty_state_keys) == 1
    assert empty_state_keys['task_initial'] == 1

def test_register_used_waf_task_keys_different_data_types(empty_state_keys):
    """Test that the function handles various valid dictionary inputs."""
    
    # Test with keys being non-string types (though generally discouraged in Waf)
    keys_mixed = {1: 'task_one', 2: 'task_two'}
    
    registerUsedWafTaskKeys(keys_mixed)
    
    assert len(empty_state_keys) == 2
    assert 1 in empty_state_keys
    assert 2 in empty_state_keys
    assert empty_state_keys[1] == 'task_one'

def test_register_used_waf_task_keys_invalid_input_type(empty_state_keys):
    """Test that passing a non-mapping object (like a list or None) raises a TypeError."""
    
    # Test with a list
    keys_list = ['task1', 'task2']
    with pytest.raises(TypeError):
        # dict.update() requires a mapping or iterable of pairs, not just a list
        registerUsedWafTaskKeys(keys_list)
        
    # Reset state after the failed test (though the test should ensure it's empty)
    zenmake.zm.waf.assist._usedWafTaskKeys.clear()

    # Test with None
    keys_none = None
    with pytest.raises(AttributeError):
        # This fails because NoneType has no update method
        registerUsedWafTaskKeys(keys_none)
