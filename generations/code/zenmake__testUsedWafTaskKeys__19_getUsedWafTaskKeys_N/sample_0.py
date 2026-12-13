import pytest
from unittest.mock import patch
from zenmake.zm.waf.assist import getUsedWafTaskKeys

# Note: In a real project setup, we would need to ensure that the underlying
# variable _usedWafTaskKeys is accessible and mutable for patching.
# Since the function under test only reads it, we must patch the variable
# *within* the zenmake.zm.waf.assist module before calling the function.

def test_get_used_waf_task_keys_populated():
    """
    Tests that the function correctly returns the pre-defined set of task keys.
    """
    expected_keys = {"task_a", "task_b", "task_c"}
    
    # Patch the variable _usedWafTaskKeys within the module where it is defined
    with patch('zenmake.zm.waf.assist._usedWafTaskKeys', new=expected_keys):
        result = getUsedWafTaskKeys()
        
        # Check type and content
        assert isinstance(result, set)
        assert result == expected_keys

def test_get_used_waf_task_keys_empty():
    """
    Tests the scenario where no WAF tasks are currently used.
    """
    expected_keys = []
    
    # Patch the variable to be an empty list
    with patch('zenmake.zm.waf.assist._usedWafTaskKeys', new=expected_keys):
        result = getUsedWafTaskKeys()
        
        assert result == []
        assert isinstance(result, list)

def test_get_used_waf_task_keys_none():
    """
    Tests the scenario where the state variable _usedWafTaskKeys is explicitly None.
    """
    # Patch the variable to be None
    with patch('zenmake.zm.waf.assist._usedWafTaskKeys', new=None):
        result = getUsedWafTaskKeys()
        
        assert result is None
