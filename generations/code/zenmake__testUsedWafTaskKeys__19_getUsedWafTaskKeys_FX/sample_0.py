import pytest
from zm.waf import assist
from zenmake.zm.waf.assist import getUsedWafTaskKeys

@pytest.fixture(autouse=True)
def setup_teardown_state():
    """
    Ensure the internal state (_usedWafTaskKeys) is reset before and after each test.
    """
    # Assuming _usedWafTaskKeys is a module-level set defined within assist.py
    # We must safely clear it for isolation.
    initial_keys = assist._usedWafTaskKeys
    initial_keys.clear()
    yield
    initial_keys.clear()

def test_initial_state_empty():
    """
    Tests that getUsedWafTaskKeys returns an empty set when no tasks have been registered.
    """
    keys = getUsedWafTaskKeys()
    assert keys == set()

def test_register_and_retrieve_single_key():
    """
    Tests registration of a single key and verification via getUsedWafTaskKeys.
    """
    key = 'task_a'
    assist.registerUsedWafTaskKeys([key])
    keys = getUsedWafTaskKeys()
    assert keys == {key}

def test_register_and_retrieve_multiple_keys():
    """
    Tests registration of multiple keys and verification via getUsedWafTaskKeys.
    """
    keys_to_register = ['t1', 't2', 't3']
    assist.registerUsedWafTaskKeys(keys_to_register)
    keys = getUsedWafTaskKeys()
    assert keys == set(keys_to_register)

def test_registration_idempotency():
    """
    Tests that registering the same key multiple times does not change the set size.
    """
    key = 'duplicate_task'
    assist.registerUsedWafTaskKeys([key])
    initial_keys = getUsedWafTaskKeys()
    assert initial_keys == {key}

    # Register it again
    assist.registerUsedWafTaskKeys([key])
    final_keys = getUsedWafTaskKeys()
    assert final_keys == {key}
    assert len(final_keys) == 1

def test_retrieval_after_multiple_register_calls():
    """
    Tests that multiple calls to registerUsedWafTaskKeys correctly merges the keys.
    """
    assist.registerUsedWafTaskKeys(['t1', 't2'])
    keys_after_first = getUsedWafTaskKeys()
    assert keys_after_first == {'t1', 't2'}

    # Register new keys
    assist.registerUsedWafTaskKeys(['t3', 't4'])
    keys_after_second = getUsedWafTaskKeys()
    assert keys_after_second == {'t1', 't2', 't3', 't4'}

    # Register overlapping keys
    assist.registerUsedWafTaskKeys(['t2', 't5'])
    keys_final = getUsedWafTaskKeys()
    assert keys_final == {'t1', 't2', 't3', 't4', 't5'}
