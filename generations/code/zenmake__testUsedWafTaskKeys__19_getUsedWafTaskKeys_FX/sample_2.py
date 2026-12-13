import os
from copy import deepcopy
from waflib.ConfigSet import ConfigSet
from waflib import Context
from zm import utils, db
from zm.waf import assist
from zm.autodict import AutoDict
from zm.constants import *
from zm.pathutils import PathsParam
from zm.features import ToolchainVars
import pytest

# Import the function under test
from zenmake.zm.waf.assist import getUsedWafTaskKeys

@pytest.fixture(autouse=True)
def setup_and_teardown_state():
    """Ensures the internal state (_usedWafTaskKeys) is clean before each test."""
    # Assuming _usedWafTaskKeys is mutable (like a list or set)
    # If it were initialized with a known base, we should preserve that.
    # Based on the original test, 'features' seems to be the default.
    
    # Save the original state if needed, but for simple testing, resetting is sufficient.
    try:
        # Reset the internal list/set to a clean default state
        assist._usedWafTaskKeys.clear()
        # Re-add the known default key if it is always present
        assist._usedWafTaskKeys.append('features')
        yield
    finally:
        # Ensure cleanup happens even if the test fails
        assist._usedWafTaskKeys.clear()
        assist._usedWafTaskKeys.append('features')


def test_initial_state_get_used_waf_task_keys():
    """
    Tests that getUsedWafTaskKeys returns the default set of keys (e.g., 'features') 
    when no tasks have been registered.
    """
    keys = getUsedWafTaskKeys()
    assert 'features' in keys
    assert len(keys) == 1


def test_registration_updates_keys():
    """
    Tests that registering tasks correctly adds them to the set of used keys.
    """
    tasks_to_register = ['t1', 't2', 'my_feature']
    
    # 1. Register the keys
    assist.registerUsedWafTaskKeys(tasks_to_register)
    
    # 2. Check the returned keys
    keys = getUsedWafTaskKeys()
    
    expected_keys = set(tasks_to_register + ['features'])
    
    assert set(keys) == expected_keys


def test_get_used_waf_task_keys_after_removal():
    """
    Tests that keys can be removed and subsequently not appear in getUsedWafTaskKeys.
    (Mimics the cleanup logic seen in the fixed test example).
    """
    tasks_to_register = ['to_be_removed', 'keep_me']
    
    # Setup: Register the tasks
    assist.registerUsedWafTaskKeys(tasks_to_register)
    
    initial_keys = getUsedWafTaskKeys()
    assert 'to_be_removed' in initial_keys
    
    # Action: Manually remove a task key
    task_to_remove = 'to_be_removed'
    assist._usedWafTaskKeys.remove(task_to_remove)
    
    # Verification
    updated_keys = getUsedWafTaskKeys()
    
    assert 'to_be_removed' not in updated_keys
    assert 'keep_me' in updated_keys
    assert 'features' in updated_keys
