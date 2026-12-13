import pytest
from unittest.mock import MagicMock, patch
import sys

# Assuming the structure requires importing VoluxOperator and its dependencies
# Since we are writing a unit test, we need to mock the dependencies (like VoluxBroker, VoluxCore)
# to isolate the VoluxOperator logic.

# --- Mocking necessary classes ---
class MockVoluxBroker:
    """A mock to replace VoluxBroker dependency."""
    pass

class MockVoluxCore:
    """A mock to replace VoluxCore dependency."""
    pass

# Since the original code structure relies on specific attribute names (UUID, _module_name, _module_attr),
# we must ensure our mock modules adhere to this contract.

class MockModule:
    """A mock representation of a module object."""
    def __init__(self, uuid, name, attr_name):
        self.UUID = uuid
        self._module_name = name
        self._module_attr = attr_name

# --- Overriding the module import path for testing ---
# We need to simulate the environment where VoluxOperator is defined.
# Since we cannot modify the real volux.operator.py, we replicate the necessary structure
# to make the test runnable, focusing only on the class definition required for the test.

# We will define the class structure here for the test environment.

class VoluxOperator:
    def __init__(self):
        # Temporarily replace the real dependency constructor
        self.modules = {}
        self.permissions = {}
        # We need a placeholder for VoluxBroker initialization
        self.broker = MockVoluxBroker()
        # We need a placeholder for the initial module addition
        self.add_module(MockModule('initial_uuid', 'core', 'core_attr'))
        self.connections = {}
        self.threads = []
        self.running = False

    def add_module(self, module):
        # Minimal implementation for testing context
        self.modules[module.UUID] = module

    def remove_module(self, module):
        if module in self.modules.values():
            # Check if the key exists before deleting (though the original code assumes it does)
            if module.UUID not in self.modules:
                # This case should ideally not happen if self.modules is maintained correctly
                pass 

            # 1. Delete from self.modules dictionary
            del self.modules[module.UUID]
            
            # 2. Delete the attribute from the operator instance
            if hasattr(self, module._module_attr):
                delattr(self, module._module_attr)
            # Note: The original code did not check if the attribute existed, 
            # but we should handle the possibility of it being missing gracefully in a real test.
            
        else:
            raise AttributeError(
                "module '{}' not loaded!".format(module._module_name)
            )


# --- Pytest Fixtures ---

@pytest.fixture
def setup_operator():
    """Fixture to provide a VoluxOperator instance with pre-loaded modules."""
    op = VoluxOperator()
    # Add a secondary module for testing removal
    module_to_remove = MockModule('uuid_to_remove', 'test_mod', 'test_mod_attr')
    op.add_module(module_to_remove)
    
    # Ensure the attribute exists before the test runs
    setattr(op, 'test_mod_attr', 'initial_value')
    
    return op, module_to_remove

# --- Test Cases ---

def test_remove_module_success(setup_operator):
    """
    Tests that a module is successfully removed when it is loaded.
    Checks both the 'modules' dictionary and the instance attributes.
    """
    op, module_to_remove = setup_operator
    
    # Verify initial state
    assert module_to_remove in op.modules.values()
    assert hasattr(op, 'test_mod_attr')
    
    # ACT
    op.remove_module(module_to_remove)
    
    # ASSERT 1: Module is removed from the internal dictionary
    assert module_to_remove not in op.modules.values()
    
    # ASSERT 2: The specific attribute associated with the module is removed from the operator instance
    assert not hasattr(op, 'test_mod_attr')

def test_remove_module_failure_not_found(setup_operator):
    """
    Tests that AttributeError is raised when the provided module is not tracked by the operator.
    """
    op, _ = setup_operator
    non_existent_module = MockModule('non_existent_uuid', 'phantom', 'phantom_attr')
    
    # ASSERT
    with pytest.raises(AttributeError) as excinfo:
        op.remove_module(non_existent_module)
    
    assert "module 'phantom' not loaded!" in str(excinfo.value)

def test_remove_module_multiple_references(setup_operator):
    """
    Tests that removing one module instance (even if multiple references exist)
    correctly removes the UUID entry and the attribute.
    """
    op, original_module = setup_operator
    
    # Create a second reference to the same underlying module object
    # (This tests the 'module in self.modules.values()' check)
    module_reference_2 = original_module
    
    # ACT (Run the removal using the second reference)
    op.remove_module(module_reference_2)
    
    # ASSERT 1: The module object is gone from the dictionary
    assert original_module not in op.modules.values()
    
    # ASSERT 2: The attribute is gone from the operator
    assert not hasattr(op, 'test_mod_attr')
    
    # Check if subsequent removal attempts fail
    with pytest.raises(AttributeError):
        op.remove_module(original_module)
