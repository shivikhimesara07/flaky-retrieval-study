import pytest
from unittest.mock import MagicMock
from zenmake.zm.waf.assist import getUsedWafTaskKeys
# We need to import the module itself to manipulate the private variable
import zenmake.zm.waf.assist as waf_assist

def test_getUsedWafTaskKeys_empty():
    """
    Test case where _usedWafTaskKeys is initialized or remains empty.
    """
    # Ensure the internal variable is set to an empty list before testing
    waf_assist._usedWafTaskKeys = []
    
    result = getUsedWafTaskKeys()
    
    assert result == []
    assert isinstance(result, list)

def test_getUsedWafTaskKeys_non_empty():
    """
    Test case where _usedWafTaskKeys contains a known set of tasks.
    """
    expected_tasks = ['clean', 'install', 'post_build']
    
    # Set the internal variable
    waf_assist._usedWafTaskKeys = expected_tasks
    
    result = getUsedWafTaskKeys()
    
    assert result == expected_tasks
    assert isinstance(result, list)
    assert len(result) == 3

def test_getUsedWafTaskKeys_tasks_with_mixed_types():
    """
    Test case where the list contains different types of keys (though ideally they are strings).
    """
    expected_tasks = [123, 'setup', 456.0]
    
    # Set the internal variable
    waf_assist._usedWafTaskKeys = expected_tasks
    
    result = getUsedWafTaskKeys()
    
    assert result == expected_tasks
    assert isinstance(result, list)

def test_getUsedWafTaskKeys_task_set_as_none(mocker):
    """
    Test case where the variable is explicitly set to None (edge case).
    """
    # We simulate a scenario where the internal state might have been improperly set.
    waf_assist._usedWafTaskKeys = None
    
    result = getUsedWafTaskKeys()
    
    assert result is None
