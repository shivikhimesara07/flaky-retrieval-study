import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys
from zenmake.zm.waf.assist import _usedWafTaskKeys

# We use a fixture or a setup method to ensure the state is clean before each test
@pytest.fixture(autouse=True)
def clean_state():
    """Clears _usedWafTaskKeys before each test."""
    _usedWafTaskKeys.clear()
    yield

def test_register_used_waf_task_keys_adds_new_keys():
    """Tests that registering keys when the set is empty successfully adds them."""
    keys_to_add = ['t1', 't2', 't3']
    
    # Initially, the set should be empty
    assert len(_usedWafTaskKeys) == 0
    
    registerUsedWafTaskKeys(keys_to_add)
    
    # Check if the keys were added
    assert _usedWafTaskKeys == set(keys_to_add)
    assert len(_usedWafTaskKeys) == 3

def test_register_used_waf_task_keys_adds_to_existing_keys():
    """Tests that registering keys when the set is non-empty correctly merges them."""
    # Setup initial state
    initial_keys = {'a', 'b'}
    _usedWafTaskKeys.update(initial_keys)
    
    new_keys = ['c', 'd']
    
    registerUsedWafTaskKeys(new_keys)
    
    expected_keys = initial_keys.union(set(new_keys))
    assert _usedWafTaskKeys == expected_keys
    assert len(_usedWafTaskKeys) == 4

def test_register_used_waf_task_keys_handles_duplicates():
    """Tests that registering keys containing duplicates does not change the set size."""
    # Setup initial state
    initial_keys = {'x'}
    _usedWafTaskKeys.add(initial_keys.pop())
    
    # Input contains duplicates and existing keys
    keys_to_add = ['x', 'y', 'y']
    
    registerUsedWafTaskKeys(keys_to_add)
    
    expected_keys = {'x', 'y'}
    assert _usedWafTaskKeys == expected_keys
    assert len(_usedWafTaskKeys) == 2

def test_register_used_waf_task_keys_with_empty_input():
    """Tests that registering an empty list or set does not change the state."""
    # Setup initial state
    initial_keys = {'k1'}
    _usedWafTaskKeys.update(initial_keys)
    
    # Test empty list
    registerUsedWafTaskKeys([])
    assert _usedWafTaskKeys == initial_keys
    
    # Test empty set
    registerUsedWafTaskKeys(set())
    assert _usedWafTaskKeys == initial_keys
