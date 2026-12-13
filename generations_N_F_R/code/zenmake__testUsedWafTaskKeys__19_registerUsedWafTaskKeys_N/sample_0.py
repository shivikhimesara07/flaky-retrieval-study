import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys, _usedWafTaskKeys

# We need to reset the state before each test to ensure isolation.
# We use a fixture for this.

@pytest.fixture(autouse=True)
def setup_state():
    """
    Fixture to ensure _usedWafTaskKeys is an empty set before each test run.
    This handles the global state modification side effect.
    """
    _usedWafTaskKeys.clear()
    yield
    _usedWafTaskKeys.clear() # Teardown

def test_register_used_waf_task_keys_basic_registration():
    """Tests that a list of new keys are correctly added to the set."""
    keys_to_register = ["task_a", "task_b", "task_c"]
    
    # Precondition check (should be empty)
    assert len(_usedWafTaskKeys) == 0
    
    # Act
    registerUsedWafTaskKeys(keys_to_register)
    
    # Assert
    expected_keys = {"task_a", "task_b", "task_c"}
    assert _usedWafTaskKeys == expected_keys
    assert len(_usedWafTaskKeys) == 3

def test_register_used_waf_task_keys_handles_duplicates():
    """Tests that the function handles duplicate keys gracefully (set size doesn't increase)."""
    # Start with some keys
    _usedWafTaskKeys.update(["existing_task"])
    
    # Input contains duplicates of existing keys
    keys_to_register = ["existing_task", "new_task", "new_task"]
    
    # Act
    registerUsedWafTaskKeys(keys_to_register)
    
    # Assert
    assert len(_usedWafTaskKeys) == 2
    assert "new_task" in _usedWafTaskKeys
    assert "existing_task" in _usedWafTaskKeys

def test_register_used_waf_task_keys_handles_empty_input():
    """Tests that passing an empty iterable does not change the state."""
    
    # Initialize with some keys
    _usedWafTaskKeys.update(["initial_key"])
    initial_size = len(_usedWafTaskKeys)
    
    # Act
    registerUsedWafTaskKeys([])
    
    # Assert
    assert len(_usedWafTaskKeys) == initial_size
    assert _usedWafTaskKeys == {"initial_key"}

def test_register_used_waf_task_keys_handles_tuples():
    """Tests that the function correctly processes keys provided as a tuple."""
    keys_to_register = ("task_x", "task_y")
    
    # Act
    registerUsedWafTaskKeys(keys_to_register)
    
    # Assert
    assert _usedWafTaskKeys == {"task_x", "task_y"}
