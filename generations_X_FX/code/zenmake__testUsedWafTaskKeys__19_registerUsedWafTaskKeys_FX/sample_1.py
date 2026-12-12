import pytest
from copy import deepcopy
from waflib.ConfigSet import ConfigSet
from waflib import Context
from zm import utils, db
from zm.waf import assist
from zm.autodict import AutoDict
from zm.constants import *
from zm.pathutils import PathsParam
from zm.features import ToolchainVars
import tests.common as cmn
from zenmake.zm.waf.assist import registerUsedWafTaskKeys

@pytest.fixture(autouse=True)
def reset_keys():
    """Fixture to ensure the global state _usedWafTaskKeys is clean before each test."""
    # Assuming _usedWafTaskKeys is the module-level set in assist.py
    assist._usedWafTaskKeys.clear()
    yield
    # Optional: ensure cleanup after the test
    assist._usedWafTaskKeys.clear()

def test_registerUsedWafTaskKeys_adds_new_keys():
    """Tests that new keys are correctly added to the internal set."""
    keys_to_add = ['t1', 't2', 't3']
    
    # Initial state check
    assert not assist._usedWafTaskKeys

    # Action
    registerUsedWafTaskKeys(keys_to_add)

    # Assertion
    assert assist._usedWafTaskKeys == set(keys_to_add)

def test_registerUsedWafTaskKeys_handles_duplicates():
    """Tests that adding existing keys does not change the set."""
    # Setup: add initial keys
    initial_keys = ['t1', 't2']
    registerUsedWafTaskKeys(initial_keys)
    
    # State check
    assert assist._usedWafTaskKeys == set(initial_keys)

    # Action: register the same keys again
    registerUsedWafTaskKeys(['t1', 't2'])

    # Assertion: the set size and content should remain unchanged
    assert assist._usedWafTaskKeys == set(initial_keys)
    assert len(assist._usedWafTaskKeys) == 2

def test_registerUsedWafTaskKeys_adds_mixed_and_new_keys():
    """Tests adding a mix of existing and new keys."""
    # Setup: add initial keys
    registerUsedWafTaskKeys(['a', 'b'])
    assert assist._usedWafTaskKeys == {'a', 'b'}

    # Action: register a mix of keys
    new_keys_and_overlap = ['b', 'c', 'd']
    registerUsedWafTaskKeys(new_keys_and_overlap)

    # Assertion: should now contain {'a', 'b', 'c', 'd'}
    expected_keys = {'a', 'b', 'c', 'd'}
    assert assist._usedWafTaskKeys == expected_keys
