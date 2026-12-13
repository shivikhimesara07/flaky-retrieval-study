import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys
from zenmake.zm.waf.assist import _usedWafTaskKeys

def test_get_used_waf_task_keys_returns_standard_list():
    """
    Test case where _usedWafTaskKeys is a non-empty list.
    """
    expected_keys = ["task_a", "task_b", "task_c"]
    # Set the mock state
    _usedWafTaskKeys = expected_keys

    result = getUsedWafTaskKeys()

    assert result == expected_keys
    assert isinstance(result, list)

def test_get_used_waf_task_keys_returns_empty_list():
    """
    Test case where _usedWafTaskKeys is an empty list.
    """
    # Set the mock state
    _usedWafTaskKeys = []

    result = getUsedWafTaskKeys()

    assert result == []
    assert isinstance(result, list)

def test_get_used_waf_task_keys_returns_none_if_unset():
    """
    Test case where _usedWafTaskKeys is explicitly None (e.g., initialization state).
    """
    # Set the mock state
    _usedWafTaskKeys = None

    result = getUsedWafTaskKeys()

    assert result is None
    assert isinstance(result, type(None))

def test_get_used_waf_task_keys_returns_tuple():
    """
    Test case where _usedWafTaskKeys is a tuple.
    """
    expected_keys = ("task_x", "task_y")
    # Set the mock state
    _usedWafTaskKeys = expected_keys

    result = getUsedWafTaskKeys()

    assert result == expected_keys
    assert isinstance(result, tuple)
