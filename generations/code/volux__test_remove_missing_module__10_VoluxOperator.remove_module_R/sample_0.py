import pytest
import uuid
import sys
from unittest.mock import MagicMock
from volux.operator import VoluxOperator

# --- Mocking Dependencies for Isolated Testing ---
# Since we don't have the actual VoluxModule definition, we create a minimal mock
# that satisfies the interface required by VoluxOperator.remove_module.

class MockVoluxModule:
    def __init__(self, name, attr_name):
        self.UUID = uuid.uuid4()
        self._module_name = name
        self._module_attr = attr_name

# Helper function to simulate the state before the test
def setup_operator(modules_to_add=None):
    vlx = VoluxOperator()
    if modules_to_add:
        for module in modules_to_add:
            vlx.modules[module.UUID] = module
    return vlx

# -------------------------------------------------

class TestVoluxOperatorRemoveModule:
    
    @pytest.fixture
    def mock_module(self):
        """Fixture providing a standard mock module."""
        return MockVoluxModule("test_module", "mock_attr")

    def test_successful_module_removal(self, mock_module):
        """
        Tests that a module is successfully removed from the operator's state 
        (modules dictionary and attributes) when it is present.
        """
        vlx = setup_operator([mock_module])
        
        # Check initial state
        assert mock_module.UUID in vlx.modules
        assert hasattr(vlx, mock_module._module_attr)

        # Action
        vlx.remove_module(mock_module)

        # Assert post-removal state
        assert mock_module.UUID not in vlx.modules
        # Check if the attribute was removed from the operator instance
        assert not hasattr(vlx, mock_module._module_attr)

    def test_module_removal_handles_multiple_modules(self, mock_module):
        """
        Tests removal when multiple modules are loaded, ensuring only the target 
        module is removed.
        """
        # Setup two modules
        mock_module_a = MockVoluxModule("module_a", "attr_a")
        mock_module_b = MockVoluxModule("module_b", "attr_b")

        # Add both
        vlx = setup_operator([mock_module_a, mock_module_b])

        # Action: Remove A
        vlx.remove_module(mock_module_a)

        # Assert A is gone
        assert mock_module_a.UUID not in vlx.modules
        assert not hasattr(vlx, "attr_a")

        # Assert B remains
        assert mock_module_b.UUID in vlx.modules
        assert hasattr(vlx, "attr_b")

    def test_remove_missing_module_raises_attribute_error(self, mock_module):
        """
        Tests that an AttributeError is raised if the provided module is not
        present in the operator's modules list.
        """
        vlx = VoluxOperator()
        
        # Create a module that was never added
        missing_module = MockVoluxModule("missing_module", "non_existent_attr")

        # Action & Assert
        with pytest.raises(AttributeError) as excinfo:
            vlx.remove_module(missing_module)
        
        # Check the error message matches the expected format
        expected_msg = "module 'missing_module' not loaded!"
        assert str(excinfo.value) == expected_msg
