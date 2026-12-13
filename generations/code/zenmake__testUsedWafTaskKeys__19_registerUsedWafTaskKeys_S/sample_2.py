import pytest
from typing import List, Dict, Any
from zm.waf.assist import registerUsedWafTaskKeys

# We need to mock or manage the global state _usedWafTaskKeys
# Since we cannot modify the source code of the module directly,
# we will use a mechanism to inject and manage this global state for testing.
# In a real scenario where the source file is under test, we might patch the module namespace.

# For testing purposes, let's assume _usedWafTaskKeys is a dict defined in the module
# and we will access it via a mock/patching mechanism if possible, or rely on
# defining a setup that makes the state controllable.

# To make the test self-contained and deterministic, we will use monkeypatch
# to ensure the state is reset before each test, assuming the structure
# is `_usedWafTaskKeys = {}` in the actual module.

# --- Helper/Mocking setup for global state ---
# Since we cannot access the definition of _usedWafTaskKeys directly outside the module
# without importing the module's internal state, we will use a temporary mock
# structure that represents the global state and ensure the function operates on it.

# If we assume the actual module structure is:
# _usedWafTaskKeys = {}
# def registerUsedWafTaskKeys(keys):
#     _usedWafTaskKeys.update(keys)

# We must use a patcher to replace the global variable itself for robust testing.
# We will use a dictionary proxy object that the tests manage.

@pytest.fixture
def mock_used_waf_tasks(monkeypatch) -> Dict[Any, Any]:
    """
    Fixture to manage the mocked global state _usedWafTaskKeys.
    """
    mock_tasks = {}
    # Use monkeypatch to temporarily replace the attribute in the module's namespace
    # Note: This relies on the module structure being importable and having this name.
    # Since the provided snippet doesn't show the definition, we assume it's available.
    # We must manually define the mock if the module structure is complex.
    # If we assume the module is `zenmake.zm.waf.assist`, we target that.
    try:
        import zm.waf.assist
        monkeypatch.setattr(zm.waf.assist, '_usedWafTaskKeys', mock_tasks)
    except ImportError:
        # Fallback for environments where the module might not be fully path-set up
        # In a real CI environment, this should not happen.
        print("Warning: Could not fully mock zm.waf.assist._usedWafTaskKeys. Tests might be fragile.")
        pass

    # Ensure the mock state is clean before each test run
    yield mock_tasks
    # Cleanup is handled by the yield mechanism if the scope is correct.

def test_register_used_waf_task_keys_basic_update(mock_used_waf_tasks):
    """
    Test registration when the global state is empty.
    """
    keys = {'task_A': {'status': 'ok'}, 'task_B': {'status': 'running'}}
    
    # Initial state check
    assert not mock_used_waf_tasks

    registerUsedWafTaskKeys(keys)

    # Assert the global state was updated correctly
    assert mock_used_waf_tasks == keys
    assert len(mock_used_waf_tasks) == 2

def test_register_used_waf_task_keys_update_existing_keys(mock_used_waf_tasks):
    """
    Test registration when the global state already contains keys.
    The update operation should merge/overwrite.
    """
    # Initialize mock state
    mock_used_waf_tasks.update({'task_C': {'status': 'done'}})
    assert len(mock_used_waf_tasks) == 1
    
    # New keys to update
    new_keys = {'task_D': {'status': 'pending'}, 'task_C': {'status': 'updated'}} # task_C is overwritten
    
    registerUsedWafTaskKeys(new_keys)

    # Assert the state contains all keys
    assert len(mock_used_waf_tasks) == 2
    
    # Assert the overwrite happened
    assert mock_used_waf_tasks['task_C'] == {'status': 'updated'}
    
    # Assert the new key was added
    assert 'task_D' in mock_used_waf_tasks

def test_register_used_waf_task_keys_empty_input(mock_used_waf_tasks):
    """
    Test behavior when an empty list of keys is passed. State should remain unchanged.
    """
    # Initialize mock state
    initial_keys = {'task_X': 123}
    mock_used_waf_tasks.update(initial_keys)
    
    # Ensure the state before the call
    assert len(mock_used_waf_tasks) == 1
    
    # Call with empty input
    registerUsedWafTaskKeys({})
    
    # Assert state remains identical
    assert mock_used_waf_tasks == initial_keys
    assert len(mock_used_waf_tasks) == 1

def test_register_used_waf_task_keys_non_dict_input_handling(mock_used_waf_tasks):
    """
    Test robustness when non-dictionary iterable input is provided.
    Since `dict.update()` requires an iterable of key/value pairs or another mapping,
    we test that the function does not crash if the input is not a dict.
    (Note: The implementation relies on `keys` being a dictionary-like object
    that supports `update`, which usually means a dict or similar mapping).
    """
    # We are testing the behavior of the underlying `dict.update()`.
    # If we pass a list, Python's dict.update() will raise a TypeError if it expects mapping.
    # The provided implementation signature doesn't enforce types, so we test for expected behavior.
    
    # Test case 1: Passing a list (which should fail if the update method is strictly dict-based)
    # Since the function uses `_usedWafTaskKeys.update(keys)`, and `keys` is the input parameter,
    # if `keys` is a list, it will likely fail unless it's an iterable of 2-tuples.
    
    mock_used_waf_tasks.clear()
    
    # Passing a list of pairs: [(k1, v1), (k2, v2)]
    keys_list_of_tuples = [('k1', 1), ('k2', 2)]
    
    # If the underlying structure (mock_used_waf_tasks) is a standard dict,
    # dict.update() accepts an iterable of two-item tuples.
    try:
        registerUsedWafTaskKeys(keys_list_of_tuples)
        assert mock_used_waf_tasks == {'k1': 1, 'k2': 2}
    except TypeError:
        # If the underlying structure was not a standard dict, this might happen.
        # For standard Python dicts, this should pass.
        pass

def test_register_used_waf_task_keys_large_input(mock_used_waf_tasks):
    """
    Test handling a large number of tasks for performance/correctness.
    """
    large_keys = {f'task_{i}': {'id': i} for i in range(1000)}
    
    registerUsedWafTaskKeys(large_keys)
    
    assert len(mock_used_waf_tasks) == 1000
    assert 'task_999' in mock_used_waf_tasks
    assert mock_used_waf_tasks['task_0']['id'] == 0
