import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys
# Need the full assist module to access internal state and helper functions
from zenmake.zm.waf.assist import _usedWafTaskKeys, registerUsedWafTaskKeys

@pytest.fixture(autouse=True)
def setup_state():
    """
    Fixture to ensure a clean state before and after each test.
    We reset the internal list/set used by the module.
    """
    # Store the original state if needed, but for simplicity, we clear it.
    _usedWafTaskKeys.clear()
    yield
    # Ensure cleanup after the test runs
    _usedWafTaskKeys.clear()


def test_get_used_waf_task_keys_initial_state():
    """
    Tests that getUsedWafTaskKeys returns an empty collection when nothing is registered.
    """
    keys = getUsedWafTaskKeys()
    assert isinstance(keys, set)
    assert len(keys) == 0


def test_get_used_waf_task_keys_after_registration():
    """
    Tests that newly registered keys are correctly returned by the function.
    """
    tasks_to_register = ['task_a', 'task_b', 'task_c']
    registerUsedWafTaskKeys(tasks_to_register)

    keys = getUsedWafTaskKeys()
    expected_keys = set(tasks_to_register)

    assert keys == expected_keys
    assert len(keys) == 3


def test_get_used_waf_task_keys_persistence_and_modification():
    """
    Tests that the state persists and changes correctly when tasks are removed or added later.
    """
    # 1. Initial registration
    initial_tasks = ['t1', 't2']
    registerUsedWafTaskKeys(initial_tasks)
    
    keys_after_initial = getUsedWafTaskKeys()
    assert keys_after_initial == set(initial_tasks)

    # 2. Add a new task
    registerUsedWafTaskKeys(['t3'])
    
    keys_after_add = getUsedWafTaskKeys()
    expected_after_add = set(['t1', 't2', 't3'])
    assert keys_after_add == expected_after_add

    # 3. Manually remove a task (mimicking internal modification)
    assert 't1' in _usedWafTaskKeys
    _usedWafTaskKeys.remove('t1')

    keys_after_remove = getUsedWafTaskKeys()
    expected_after_remove = set(['t2', 't3'])
    assert keys_after_remove == expected_after_remove


def test_get_used_waf_task_keys_empty_registration_followed_by_update():
    """
    Tests that if the state is reset (or starts empty), subsequent registration works fine.
    """
    # Ensure state is clear (handled by fixture, but explicit check)
    assert len(getUsedWafTaskKeys()) == 0
    
    new_tasks = ['start_task']
    registerUsedWafTaskKeys(new_tasks)
    
    keys = getUsedWafTaskKeys()
    assert keys == set(new_tasks)
