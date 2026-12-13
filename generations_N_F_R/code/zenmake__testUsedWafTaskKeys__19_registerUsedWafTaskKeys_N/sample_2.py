import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys, _usedWafTaskKeys
from typing import List, Iterable

# Define a fixture to ensure the state variable is clean before every test
@pytest.fixture(autouse=True)
def clean_waf_tasks():
    """Resets the global _usedWafTaskKeys dictionary before each test."""
    _usedWafTaskKeys.clear()
    yield

def test_register_used_waf_task_keys_adds_new_keys():
    """
    Tests that the function correctly adds new keys to the internal dictionary.
    """
    keys_to_add: List[str] = ["task_a", "task_b", "task_c"]
    
    registerUsedWafTaskKeys(keys_to_add)
    
    # Check the state after the call
    assert _usedWafTaskKeys == {"task_a", "task_b", "task_c"}
    assert len(_usedWafTaskKeys) == 3

def test_register_used_waf_task_keys_handles_empty_input():
    """
    Tests that passing an empty iterable does not change the state.
    """
    # The fixture ensures _usedWafTaskKeys starts empty.
    registerUsedWafTaskKeys([])
    
    assert _usedWafTaskKeys == set()
    assert len(_usedWafTaskKeys) == 0

def test_register_used_waf_task_keys_handles_existing_keys_and_merges():
    """
    Tests that the function correctly merges new keys, even if some are duplicates.
    (Since dict.update() is used, it handles merging gracefully.)
    """
    # Manually pre-populate the state for this test case
    _usedWafTaskKeys.update({"existing_a", "existing_b"})
    
    new_keys: List[str] = ["existing_a", "new_c", "new_d"]
    
    registerUsedWafTaskKeys(new_keys)
    
    # We expect 4 unique keys: existing_a, existing_b, new_c, new_d
    expected_keys = {"existing_a", "existing_b", "new_c", "new_d"}
    assert _usedWafTaskKeys == expected_keys
    assert len(_usedWafTaskKeys) == 4

def test_register_used_waf_task_keys_accepts_set_input():
    """
    Tests that the function works correctly when the input is a set.
    """
    keys_to_add = {"task_x", "task_y"}
    
    registerUsedWafTaskKeys(keys_to_add)
    
    assert _usedWafTaskKeys == {"task_x", "task_y"}
    assert len(_usedWafTaskKeys) == 2

def test_register_used_waf_task_keys_raises_type_error_for_non_iterable():
    """
    Tests that providing a non-iterable type (like an integer) results in a TypeError, 
    which is the expected behavior of dict.update().
    """
    with pytest.raises(TypeError):
        registerUsedWafTaskKeys(123)
