import pytest
from typing import List, Set
from zenmake.zm.waf.assist import registerUsedWafTaskKeys

# Since _usedWafTaskKeys is a module-level variable, we need to ensure it exists
# and is mutable for testing purposes. We will use monkeypatch to control its state.

def test_register_used_waf_task_keys_basic_registration(monkeypatch):
    """Tests registration with a simple list of keys."""
    # Setup the mock global state
    mock_keys = set()
    monkeypatch.setattr("zenmake.zm.waf.assist._usedWafTaskKeys", mock_keys)

    test_keys = ["key_a", "key_b"]
    registerUsedWafTaskKeys(test_keys)

    # Assert that the global set was updated
    assert mock_keys == set(["key_a", "key_b"])

def test_register_used_waf_task_keys_with_duplicates(monkeypatch):
    """Tests that duplicate keys are handled correctly (i.e., no duplicates in the set)."""
    # Setup the mock global state
    mock_keys = set()
    monkeypatch.setattr("zenmake.zm.waf.assist._usedWafTaskKeys", mock_keys)

    test_keys = ["key_c", "key_c", "key_d"]
    registerUsedWafTaskKeys(test_keys)

    # Assert the result is a set containing unique items
    assert mock_keys == set(["key_c", "key_d"])

def test_register_used_waf_task_keys_empty_input(monkeypatch):
    """Tests handling when an empty list of keys is provided."""
    # Setup the mock global state
    mock_keys = set()
    monkeypatch.setattr("zenmake.zm.waf.assist._usedWafTaskKeys", mock_keys)

    empty_keys = []
    registerUsedWafTaskKeys(empty_keys)

    # Assert that the set remains empty
    assert mock_keys == set()

def test_register_used_waf_task_keys_updates_existing_keys(monkeypatch):
    """Tests that subsequent calls correctly update the existing set of keys."""
    # Setup the initial mock global state
    initial_keys = set(["key_initial_1"])
    monkeypatch.setattr("zenmake.zm.waf.assist._usedWafTaskKeys", initial_keys)

    # First call (initial state)
    registerUsedWafTaskKeys(["key_initial_1"])
    assert len(initial_keys) == 1
    assert initial_keys == set(["key_initial_1"])

    # Second call (adding new keys)
    new_keys = ["key_new_2", "key_new_3"]
    registerUsedWafTaskKeys(new_keys)

    # Assert the set was updated correctly
    assert len(initial_keys) == 3
    assert initial_keys == set(["key_initial_1", "key_new_2", "key_new_3"])

def test_register_used_waf_task_keys_handles_mixed_data_types_if_possible(monkeypatch):
    """
    Tests if the function handles non-string elements, assuming the usage context 
    allows them (though typically keys are strings).
    """
    # Setup the mock global state
    mock_keys = set()
    monkeypatch.setattr("zenmake.zm.waf.assist._usedWafTaskKeys", mock_keys)

    # Python sets allow mixed types, so this tests the behavior of .update()
    mixed_keys = ["str_key", 123, True]
    registerUsedWafTaskKeys(mixed_keys)

    # Assert that all elements were added
    assert mock_keys == set(["str_key", 123, True])
