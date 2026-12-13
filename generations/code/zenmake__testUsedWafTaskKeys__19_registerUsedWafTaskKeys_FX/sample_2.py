import pytest
from zenmake.zm.waf.assist import registerUsedWafTaskKeys

# We need to access the internal state for setup and teardown, mimicking the pattern 
# shown in the provided examples.
import zenmake.zm.waf.assist as assist

@pytest.fixture(autouse=True)
def setup_and_teardown_state():
    """Ensures the internal state is clean before and after each test."""
    # Ensure the state is clear before the test runs
    assist._usedWafTaskKeys.clear()
    
    yield
    
    # Ensure the state is clear after the test runs
    assist._usedWafTaskKeys.clear()

def test_register_used_waf_task_keys_basic_registration():
    """Tests that new keys are correctly added to the set."""
    keys_to_register = ['t1', 't2', 't3']
    
    # The state should be empty initially (guaranteed by fixture)
    assert not assist._usedWafTaskKeys
    
    registerUsedWafTaskKeys(keys_to_register)
    
    assert assist._usedWafTaskKeys == set(keys_to_register)

def test_register_used_waf_task_keys_idempotency():
    """Tests that registering existing keys does not change the set size or content."""
    keys_to_register = ['t1', 't2']
    
    # Initial registration
    registerUsedWafTaskKeys(keys_to_register)
    assert assist._usedWafTaskKeys == set(keys_to_register)
    
    # Re-register the same keys
    registerUsedWafTaskKeys(keys_to_register)
    assert assist._usedWafTaskKeys == set(keys_to_register)
    
    # Register a mix (some new, some old)
    keys_mixed = ['t1', 't3'] # t3 is new, t1 is old
    registerUsedWafTaskKeys(keys_mixed)
    
    assert assist._usedWafTaskKeys == set(['t1', 't2', 't3'])
    
def test_register_used_waf_task_keys_empty_input():
    """Tests that registering an empty list/set has no effect."""
    initial_keys = {'existing'}
    assist._usedWafTaskKeys.add('existing')
    
    registerUsedWafTaskKeys([])
    assert assist._usedWafTaskKeys == initial_keys
    
    registerUsedWafTaskKeys(set())
    assert assist._usedWafTaskKeys == initial_keys

def test_register_used_waf_task_keys_with_duplicates():
    """Tests that duplicate keys in the input iterable are handled correctly by the underlying set update."""
    keys_with_duplicates = ['a', 'b', 'a', 'c', 'b']
    
    registerUsedWafTaskKeys(keys_with_duplicates)
    
    expected = {'a', 'b', 'c'}
    assert assist._usedWafTaskKeys == expected
