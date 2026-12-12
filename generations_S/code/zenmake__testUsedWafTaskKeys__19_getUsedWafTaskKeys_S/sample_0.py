import pytest
from unittest.mock import MagicMock
import os
import sys
from copy import deepcopy

# Ensure the zenmake package structure is available for imports
# Assuming the test runner environment handles path setup, 
# we import the target function and its module dependencies.
# We need to import the module to manipulate the internal state variable.
from zenmake.zm.waf.assist import getUsedWafTaskKeys, _usedWafTaskKeys 
from zm.autodict import AutoDict
from zm.waf import Context

# Define a fake context for dependency requirements (though the function itself
# is stateless, it exists within the WAF system context).
class FakeContext(Context):
    pass

def test_getUsedWafTaskKeys_empty_state():
    """
    Tests that the function returns an empty list when no Waf tasks have been used.
    """
    # Ensure the internal state is clean before the test
    _usedWafTaskKeys.clear()
    
    keys = getUsedWafTaskKeys()
    
    assert isinstance(keys, list)
    assert len(keys) == 0
    assert keys == []

def test_getUsedWafTaskKeys_populates_correctly():
    """
    Tests the function when the internal state has been correctly populated 
    by the WAF process.
    """
    expected_tasks = ['task_a', 'task_b', 'task_c']
    
    # Simulate the WAF process having populated the internal state
    _usedWafTaskKeys.clear()
    _usedWafTaskKeys.extend(expected_tasks)
    
    keys = getUsedWafTaskKeys()
    
    assert keys == expected_tasks
    # Ensure the returned list is a copy, not a reference to the internal state
    keys.append('test_append')
    
    # Check that the internal state remains unchanged
    assert _usedWafTaskKeys == expected_tasks

def test_getUsedWafTaskKeys_handles_mixed_content():
    """
    Tests the function when the internal state contains mixed types (e.g., 
    some tasks might be complex objects, although typically they are strings).
    We assert that the function returns exactly what was stored.
    """
    # Use a list of mixed elements to simulate real-world complexity 
    # (though typical Waf tasks are strings)
    mixed_tasks = [
        'task_x', 
        'task_y', 
        1234, 
        None
    ]
    
    # Simulate population
    _usedWafTaskKeys.clear()
    _usedWafTaskKeys.extend(mixed_tasks)
    
    keys = getUsedWafTaskKeys()
    
    assert keys == mixed_tasks
    assert len(keys) == 4

def test_getUsedWafTaskKeys_immutability_check():
    """
    Ensures that modifying the returned list does not alter the internal state.
    """
    initial_tasks = ['A', 'B']
    _usedWafTaskKeys.clear()
    _usedWafTaskKeys.extend(initial_tasks)
    
    # Get the reference
    keys = getUsedWafTaskKeys()
    
    # Modify the local copy
    keys.append('C')
    
    # Assert that the internal state remains unchanged
    assert _usedWafTaskKeys == initial_tasks
