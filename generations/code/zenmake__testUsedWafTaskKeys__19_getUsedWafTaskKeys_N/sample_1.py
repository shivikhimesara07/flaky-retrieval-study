import pytest
from unittest.mock import patch

# We need to import the function under test.
from zenmake.zm.waf.assist import getUsedWafTaskKeys

# The target module where the variable lives is zenmake.zm.waf.assist
TARGET_MODULE = 'zenmake.zm.waf.assist'

def test_get_used_waf_task_keys_returns_populated_list():
    """
    Tests that the function correctly returns a non-empty list when the internal state is populated.
    """
    expected_keys = ["task_a", "task_b", "task_c"]
    
    # Use patch to temporarily replace the internal variable _usedWafTaskKeys 
    # in the target module before the function is called.
    with patch(f'{TARGET_MODULE]._usedWafTaskKeys', expected_keys):
        result = getUsedWafTaskKeys()
        assert result == expected_keys
        assert len(result) > 0

def test_get_used_waf_task_keys_returns_empty_list():
    """
    Tests that the function returns an empty list when the internal state is empty.
    """
    expected_keys = []

    with patch(f'{TARGET_MODULE]._usedWafTaskKeys', expected_keys):
        result = getUsedWafTaskKeys()
        assert result == expected_keys
        assert len(result) == 0

def test_get_used_waf_task_keys_returns_none_if_uninitialized():
    """
    Tests the behavior when _usedWafTaskKeys might be None (edge case).
    """
    # We assume the implementation relies on a list/collection. If it's None, 
    # the function should return None.
    with patch(f'{TARGET_MODULE]._usedWafTaskKeys', None):
        result = getUsedWafTaskKeys()
        assert result is None

def test_get_used_waf_task_keys_returns_set_if_set_provided():
    """
    Tests that the function handles and returns a set correctly if that is the type used.
    (Since the function just returns the variable, it should return whatever type it is given).
    """
    expected_keys = {"task_x", "task_y"}
    
    with patch(f'{TARGET_MODULE]._usedWafTaskKeys', expected_keys):
        result = getUsedWafTaskKeys()
        assert result == expected_keys
        assert isinstance(result, set)
