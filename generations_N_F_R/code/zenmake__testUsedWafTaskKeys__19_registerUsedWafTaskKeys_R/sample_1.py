import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys, _usedWafTaskKeys

@pytest.fixture(autouse=True)
def reset_used_waf_tasks():
    """Fixture to ensure _usedWafTaskKeys is clean before each test."""
    _usedWafTaskKeys.clear()

def test_register_used_waf_tasks_basic_addition():
    """Test that new keys are correctly added to the set."""
    keys_to_add = ['t1', 't2', 't3']
    
    # Check initial state
    assert not _usedWafTaskKeys

    registerUsedWafTaskKeys(keys_to_add)

    # Check final state
    assert _usedWafTaskKeys == set(keys_to_add)

def test_register_used_waf_tasks_handling_duplicates():
    """Test that duplicates in the input iterable do not change the final set content."""
    initial_keys = ['t_a', 't_b']
    registerUsedWafTaskKeys(initial_keys)
    assert _usedWafTaskKeys == set(initial_keys)

    # Add keys with duplicates
    keys_with_duplicates = ['t_a', 't_c', 't_a']
    registerUsedWafTaskKeys(keys_with_duplicates)

    # The set should only contain unique elements
    assert _usedWafTaskKeys == {'t_a', 't_b', 't_c'}

def test_register_used_waf_tasks_from_set_input():
    """Test functionality when the input is already a set."""
    initial_keys = {'t_x', 't_y'}
    
    # Use a copy of the set for input to ensure we don't modify the test fixture
    keys_to_add = initial_keys.copy() 
    
    registerUsedWafTaskKeys(keys_to_add)
    
    assert _usedWafTaskKeys == initial_keys

def test_register_used_waf_tasks_empty_input():
    """Test that passing an empty iterable does not change the state."""
    # Setup initial state
    initial_keys = {'t_a', 't_b'}
    _usedWafTaskKeys.update(initial_keys) 
    
    # Test empty list
    registerUsedWafTaskKeys([])
    assert _usedWafTaskKeys == initial_keys

    # Test empty tuple
    registerUsedWafTaskKeys(())
    assert _usedWafTaskKeys == initial_keys

def test_register_used_waf_tasks_from_none_input_raises_type_error():
    """
    Test that providing None (which is not an iterable) raises TypeError, 
    as set.update() requires an iterable.
    """
    with pytest.raises(TypeError):
        registerUsedWafTaskKeys(None)
