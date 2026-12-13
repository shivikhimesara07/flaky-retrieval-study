import pytest
import uuid
from unittest.mock import MagicMock, Mock
from volux.operator import VoluxOperator
# Assuming VoluxModule is the base class structure required for UUID etc.
# We will define a mock structure based on the usage in the provided code snippets.

class MockVoluxModule:
    """A mock module designed to mimic the structure expected by VoluxOperator."""
    def __init__(self, name, attr_name):
        self.UUID = uuid.uuid4()
        self._module_name = name
        self._module_attr = attr_name

    def __eq__(self, other):
        # Necessary for the `if module in self.modules.values():` check to work correctly
        return isinstance(other, MockVoluxModule)

# We need to simulate how VoluxOperator stores modules, which seems to be by UUID
# but the removal logic checks for object equality in values.

def setup_operator(module):
    """Helper function to set up the VoluxOperator state for a test."""
    vlx = VoluxOperator()
    # Manually populate vlx.modules to simulate a successful add_module
    # Since the target code uses: `if module in self.modules.values():`
    # we must ensure the object is present in the values.
    vlx.modules[module.UUID] = module
    return vlx

class TestVoluxOperatorRemoveModule:

    def setup_method(self):
        # This method is not strictly necessary if we use fixture setup,
        # but it ensures clean state if needed.
        pass

    def test_remove_module_success(self):
        """
        Tests that a module is successfully removed from the operator when it exists.
        """
        # 1. Setup the module and operator
        mock_module = MockVoluxModule("test_module", "mock_attr")
        vlx = setup_operator(mock_module)
        
        # Check initial state
        initial_modules = set(vlx.modules.values())
        assert mock_module in initial_modules
        
        # Check that the attribute exists before removal
        assert hasattr(vlx, mock_module._module_attr)
        
        # 2. Execute the method under test
        vlx.remove_module(mock_module)
        
        # 3. Assert the results
        
        # Check 3a: Module is removed from the dictionary values
        assert mock_module not in vlx.modules.values()
        
        # Check 3b: The attribute on the operator is removed
        assert not hasattr(vlx, mock_module._module_attr)
        
        # Check 3c: The dictionary size is reduced
        assert len(vlx.modules) == 0 # Since we only added one

    def test_remove_missing_module_raises_attribute_error(self):
        """
        Tests that an AttributeError is raised when the provided module is not loaded.
        """
        # 1. Setup a clean operator state
        vlx = VoluxOperator()
        
        # 2. Create a module that is guaranteed not to be in vlx.modules
        missing_module = MockVoluxModule("missing_module", "some_attr")

        # 3. Assert that the correct exception is raised
        with pytest.raises(AttributeError) as excinfo:
            vlx.remove_module(missing_module)
        
        # Check the message content
        expected_message = "module 'missing_module' not loaded!"
        assert expected_message in str(excinfo.value)
        
        # Verify no state change happened (though removal shouldn't happen anyway)
        assert len(vlx.modules) == 0
