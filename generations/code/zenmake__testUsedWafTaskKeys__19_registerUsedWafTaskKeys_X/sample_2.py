import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys

# Since the function modifies module-level state (_usedWafTaskKeys),
# we need a fixture or setup/teardown to ensure isolation between tests.
@pytest.fixture(autouse=True)
def reset_waf_keys():
    """Resets the internal state before each test."""
    # Assuming _usedWafTaskKeys is accessible and mutable like in the existing test
    if hasattr(registerUsedWafTaskKeys.__module__, '_usedWafTaskKeys'):
        registerUsedWafTaskKeys.__module__._usedWafTaskKeys.clear()
    else:
        # Fallback if internal structure changes, though discouraged
        pass

def test_register_basic_addition():
    """Test that basic keys are registered when the state is empty."""
    new_keys = ['task_a', 'task_b']
    registerUsedWafTaskKeys(new_keys)
    
    expected = {'task_a', 'task_b'}
    # We rely on getUsedWafTaskKeys() (which is typically exposed in the module)
    # or directly check the internal state for verification.
    assert registerUsedWafTaskKeys.__module__._usedWafTaskKeys == expected

def test_register_with_existing_keys():
    """Test that new keys are successfully added to existing keys."""
    
    # Setup initial state
    initial_keys = {'setup', 'build'}
    registerUsedWafTaskKeys.__module__._usedWafTaskKeys = initial_keys.copy()
    
    new_keys = ['test_run', 'deploy']
    registerUsedWafTaskKeys(new_keys)
    
    expected = initial_keys.union(set(new_keys))
    assert registerUsedWafTaskKeys.__module__._usedWafTaskKeys == expected

def test_register_with_duplicate_keys():
    """Test that registering keys that already exist does not change the set."""
    
    # Setup initial state
    initial_keys = {'t1', 't2'}
    registerUsedWafTaskKeys.__module__._usedWafTaskKeys = initial_keys.copy()
    
    # Attempt to register the same keys again
    keys_to_register = ['t1', 't2']
    registerUsedWafTaskKeys(keys_to_register)
    
    expected = initial_keys
    assert registerUsedWafTaskKeys.__module__._usedWafTaskKeys == expected

def test_register_with_empty_list():
    """Test that registering an empty list does not change the state."""
    
    # Setup initial state
    initial_keys = {'active_task'}
    registerUsedWafTaskKeys.__module__._usedWafTaskKeys = initial_keys.copy()
    
    # Register empty list
    registerUsedWafTaskKeys([])
    
    expected = initial_keys
    assert registerUsedWafTaskKeys.__module__._usedWafTaskKeys == expected

def test_register_from_set():
    """Test that registration works correctly when passed a set instead of a list."""
    
    key_set = {'s1', 's2', 's3'}
    registerUsedWafTaskKeys(key_set)
    
    expected = key_set
    assert registerUsedWafTaskKeys.__module__._usedWafTaskKeys == expected
