import pytest
from unittest.mock import MagicMock, Mock
from volux.operator import VoluxOperator

# --- Mock Classes ---
# We need a basic mock module to test the operator's functionality
class MockModule:
    def __init__(self, name, uuid_str):
        self._module_name = name
        self.UUID = uuid_str
        # Simulate the attribute name dynamically created by VoluxOperator
        self._module_attr = f"_{name.lower()}_instance"

# --- Fixtures ---

@pytest.fixture
def vlx():
    """Fixture for a clean VoluxOperator instance."""
    # We must ensure the fixture is clean, as VoluxOperator initializes modules
    vlx = VoluxOperator()
    # Clear the modules list created during initialization for controlled testing
    vlx.modules = {}
    return vlx

@pytest.fixture
def mock_module_a():
    """Fixture for a module that exists."""
    return MockModule("ModuleA", "uuid-a")

@pytest.fixture
def mock_module_b():
    """Fixture for a module that does not exist."""
    return MockModule("ModuleB", "uuid-b")

# --- Test Class ---

class TestVoluxOperatorRemoveModule:
    
    def setup_existing_module(self, vlx, module):
        """Helper to set up the state before removal: module is in self.modules 
        and the corresponding attribute exists."""
        
        # 1. Add the module to the dictionary (simulating add_module)
        vlx.modules[module.UUID] = module
        
        # 2. Add the corresponding attribute to the operator instance
        setattr(vlx, module._module_attr, module)

    def test_remove_existing_module_success(self, vlx, mock_module_a):
        """
        Tests that removing an existing module removes the module from the
        internal dictionary and deletes the corresponding attribute.
        """
        self.setup_existing_module(vlx, mock_module_a)
        
        # Pre-check state
        assert mock_module_a in vlx.modules.values()
        assert hasattr(vlx, mock_module_a._module_attr)

        # Act
        vlx.remove_module(mock_module_a)

        # Post-check state
        assert mock_module_a not in vlx.modules.values()
        assert not hasattr(vlx, mock_module_a._module_attr)

    def test_remove_missing_module_raises_attributeerror(self, vlx, mock_module_b):
        """
        Tests that calling remove_module with a module not tracked by the 
        operator raises an AttributeError.
        """
        
        # Ensure the module is genuinely missing from the operator's perspective
        # (We don't need to set up the state, as the failure case is based on the check)
        
        with pytest.raises(AttributeError) as excinfo:
            vlx.remove_module(mock_module_b)
        
        # Check the error message content
        assert f"module '{mock_module_b._module_name}' not loaded!" in str(excinfo.value)

    def test_remove_module_handles_empty_modules_dict(self, vlx, mock_module_a):
        """
        Tests the behavior when the modules dictionary is empty (though this is usually
        prevented by VoluxCore initialization, it tests the conditional logic).
        """
        vlx.modules = {}
        
        # We need to manually set the attribute for the test to reach the check
        setattr(vlx, mock_module_a._module_attr, mock_module_a)

        # Act
        with pytest.raises(AttributeError):
            vlx.remove_module(mock_module_a)
