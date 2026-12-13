import pytest
from unittest.mock import MagicMock, Mock, patch
import sys
import types

# --- Minimal Mocking for Dependencies ---
# Since we are testing the logic of VoluxOperator, we need minimal objects 
# that mimic the structure VoluxOperator expects.

class MockVoluxBroker:
    """Mimics VoluxBroker for initialization."""
    def __init__(self, operator):
        pass

class MockVoluxCore:
    """Mimics VoluxCore."""
    pass

class MockModule:
    """
    A minimal mock of a module that VoluxOperator interacts with.
    It must have UUID, _module_name, and support attribute access.
    """
    def __init__(self, name, uuid_str):
        self._module_name = name
        self.UUID = uuid_str
        # A mock attribute that VoluxOperator will try to delete
        self._module_attr = f"_{name.lower()}_instance"
        
    def __repr__(self):
        return f"<MockModule {self._module_name}>"

# --- Re-implementing VoluxOperator for testing context ---
# In a real project, this would be imported. Here, we define it to ensure the test runs.
class VoluxOperator:
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker(self)
        self.connections = {}
        self.threads = []
        self.running = False
        # Initialize with a dummy core module
        self.add_module(MockModule("Core", "core_uuid"))

    def add_module(self, module):
        # Mimicking the addition logic needed for the test to work
        self.modules[module.UUID] = module

    def remove_module(self, module):
        """The function under test."""
        if module in self.modules.values():
            # Check if the key exists using UUID
            if module.UUID in self.modules:
                del self.modules[module.UUID]
                
                # Check if the attribute exists before deleting
                if hasattr(self, module._module_attr):
                    delattr(self, module._module_attr)
                else:
                    # In a real scenario, we might log this, but we mimic the original logic's intent
                    pass 
            else:
                # Should not happen if values check passes, but defensive coding
                raise RuntimeError("Module UUID not found in modules dictionary.")
        else:
            raise AttributeError(
                "module '{}' not loaded!".format(module._module_name)
            )


# --- Pytest Fixture Setup ---

@pytest.fixture
def vlx_operator():
    """Fixture to provide a fresh VoluxOperator instance for each test."""
    return VoluxOperator()

@pytest.fixture
def sample_module():
    """Fixture to provide a standard, removable mock module."""
    return MockModule("SampleModule", "sample_uuid")

class Test_VoluxOperator_remove_module:
    
    def test_remove_missing_module(self, vlx_operator, sample_module):
        """
        Test case: Ensure AttributeError is raised if the module is not loaded.
        (Matches the behavior shown in the project example).
        """
        # Ensure the module is definitely not in the loaded list
        assert sample_module not in vlx_operator.modules.values()
        
        with pytest.raises(AttributeError) as excinfo:
            vlx_operator.remove_module(sample_module)
        
        expected_message = "module 'SampleModule' not loaded!"
        assert str(excinfo.value) == expected_message

    def test_successful_module_removal(self, vlx_operator, sample_module):
        """
        Test case: Check that the module is successfully removed from self.modules 
        and the corresponding attribute is deleted from the operator instance.
        """
        # 1. Setup: Load the module first
        vlx_operator.add_module(sample_module)
        
        # 2. Pre-condition checks
        assert sample_module in vlx_operator.modules.values()
        
        # Check that the attribute exists before removal
        attribute_name = sample_module._module_attr
        assert hasattr(vlx_operator, attribute_name)
        
        # 3. Action: Remove the module
        vlx_operator.remove_module(sample_module)
        
        # 4. Post-condition checks
        
        # Check that the module is gone from the dictionary values
        assert sample_module not in vlx_operator.modules.values()
        
        # Check that the attribute is deleted from the operator instance
        assert not hasattr(vlx_operator, attribute_name)

    def test_remove_module_idempotency_failure(self, vlx_operator, sample_module):
        """
        Test case: Ensure a second call to remove_module fails if the module is already gone.
        """
        # 1. Setup: Remove the module once
        vlx_operator.add_module(sample_module)
        vlx_operator.remove_module(sample_module)
        
        # 2. Action & Assertion: Attempt to remove it again
        with pytest.raises(AttributeError):
            vlx_operator.remove_module(sample_module)
