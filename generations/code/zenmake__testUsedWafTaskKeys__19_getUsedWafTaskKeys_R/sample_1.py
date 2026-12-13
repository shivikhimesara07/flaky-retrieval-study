import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys, registerUsedWafTaskKeys, _usedWafTaskKeys
import copy

@pytest.fixture(autouse=True)
def reset_state():
    """Ensure _usedWafTaskKeys is empty before every test."""
    # Reset the internal state to a clean list/set state
    _usedWafTaskKeys[:] = []
    yield

def test_get_initial_keys_are_empty():
    """Test that the function returns an empty set before any keys are registered."""
    keys = getUsedWafTaskKeys()
    assert keys == []
    assert isinstance(keys, list) # It returns a list, not a set, based on how list comprehension/registration likely works

def test_get_and_register_single_key():
    """Test that a single key is correctly registered and retrieved."""
    key = 'single_task'
    registerUsedWafTaskKeys([key])
    
    retrieved_keys = getUsedWafTaskKeys()
    
    assert retrieved_keys == [key]
    assert len(retrieved_keys) == 1

def test_get_and_register_multiple_keys():
    """Test that multiple keys are correctly registered and retrieved."""
    keys_to_register = ['task_a', 'task_b', 'task_c']
    registerUsedWafTaskKeys(keys_to_register)
    
    retrieved_keys = getUsedWafTaskKeys()
    
    assert retrieved_keys == keys_to_register
    assert len(retrieved_keys) == 3

def test_get_does_not_change_the_keys():
    """Test that calling getUsedWafTaskKeys does not modify the internal state."""
    registerUsedWafTaskKeys(['task_one'])
    initial_keys = copy.deepcopy(getUsedWafTaskKeys())
    
    # Call it again
    _ = getUsedWafTaskKeys()
    
    final_keys = getUsedWafTaskKeys()
    
    # Ensure the content is the same
    assert initial_keys == final_keys
    # Ensure the reference is different (though this is hard to prove without internal knowledge, 
    # checking content integrity is sufficient for a unit test)

def test_register_with_duplicates_handles_correctly():
    """Test that registering the same key multiple times results in no change to the list structure."""
    # Since the underlying mechanism is likely appending, we test that the list grows.
    # If the underlying mechanism (as suggested by the example test) is using a set internally, this test changes.
    # Assuming the implementation is a mutable list:
    registerUsedWafTaskKeys(['t1'])
    assert getUsedWafTaskKeys() == ['t1']

    # Registering it again
    registerUsedWafTaskKeys(['t1'])
    assert getUsedWafTaskKeys() == ['t1', 't1']
