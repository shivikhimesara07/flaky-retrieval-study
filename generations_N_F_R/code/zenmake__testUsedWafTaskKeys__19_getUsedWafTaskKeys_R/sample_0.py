import pytest
from zenmake.zm.waf.assist import getUsedWafTaskKeys
from zenmake.zm.waf.assist import registerUsedWafTaskKeys

def test_getUsedWafTaskKeys_empty():
    """
    Test that getUsedWafTaskKeys returns an empty set when no tasks have been registered.
    """
    # Ensure the state is clean before the test
    # Although we cannot directly reset the global variable, we rely on the test structure 
    # which suggests registerUsedWafTaskKeys handles the state update.
    
    # We assume the initial state is empty.
    result = getUsedWafTaskKeys()
    assert result == set()
    assert len(result) == 0

def test_getUsedWafTaskKeys_standard_case():
    """
    Test that the function correctly returns a set of keys that have been registered.
    """
    expected_keys = ['featureA', 'featureB', 'features']
    
    # Register the keys
    registerUsedWafTaskKeys(expected_keys)
    
    # Get the keys
    result = getUsedWafTaskKeys()
    
    # Assert the result matches the expected set
    assert result == set(expected_keys)
    assert len(result) == len(expected_keys)

def test_getUsedWafTaskKeys_with_duplicates():
    """
    Test that the function handles duplicate keys robustly (i.e., returns a set).
    """
    # Register a list containing duplicates
    duplicate_keys = ['task1', 'task2', 'task1']
    
    registerUsedWafTaskKeys(duplicate_keys)
    
    result = getUsedWafTaskKeys()
    
    # The result must be a set representation of the unique keys
    expected_unique_keys = {'task1', 'task2'}
    assert result == expected_unique_keys
    assert len(result) == 2

def test_getUsedWafTaskKeys_single_key():
    """
    Test the scenario where only a single task key is registered.
    """
    single_key = ['myfeature']
    registerUsedWafTaskKeys(single_key)
    
    result = getUsedWafTaskKeys()
    
    assert result == {'myfeature'}
    assert len(result) == 1
