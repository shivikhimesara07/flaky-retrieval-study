import pytest
from unittest.mock import MagicMock, patch
from volux.operator import VoluxOperator

# --- Mock Dependencies Setup ---
# We need to mock classes that VoluxOperator depends on to ensure the test runs cleanly
# without needing a full environment setup.

class MockVoluxBroker:
    def __init__(self, operator):
        pass

class MockVoluxCore:
    pass

# Patch dependencies used in VoluxOperator.__init__
@pytest.fixture(autouse=True)
def setup_operator():
    with patch('volux.operator.VoluxBroker', MockVoluxBroker), \
         patch('volux.operator.VoluxCore', MockVoluxCore):
        # Instantiate the operator, which will now use the mocks
        vlx = VoluxOperator()
        yield vlx

# --- Helper Function for Mock Modules ---
def create_mock_module(uuid_str, name, attr_name):
    """Creates a mock module object matching the structure required by remove_module."""
    mock_module = MagicMock()
    mock_module.UUID = uuid_str
    mock_module._module_name = name
    mock_module._module_attr = attr_name
    return mock_module

class Test_VoluxOperator:
    """Tests for VoluxOperator methods."""

    def test_remove_module_success(self, setup_operator: VoluxOperator):
        """
        Tests that a module is successfully removed from the operator,
        and its associated attribute is deleted.
        """
        vlx = setup_operator
        
        # 1. Setup: Create mock module and load it
        module_uuid = "test-module-uuid"
        module_attr_name = "test_module_instance"
        
        module_to_remove = create_mock_module(
            uuid_str=module_uuid,
            name="TestModule",
            attr_name=module_attr_name
        )

        # Simulate adding the module (needed to populate self.modules and self)
        vlx.modules[module_uuid] = module_to_remove
        setattr(vlx, module_attr_name, module_to_remove)

        # Assert initial state
        assert module_to_remove in vlx.modules.values()
        assert hasattr(vlx, module_attr_name)

        # 2. Action: Remove the module
        vlx.remove_module(module_to_remove)

        # 3. Assertions: Check final state
        # Check if it was removed from the dictionary
        assert module_to_remove not in vlx.modules.values()
        assert module_uuid not in vlx.modules
        
        # Check if the associated attribute was deleted
        assert not hasattr(vlx, module_attr_name)

    def test_remove_module_missing(self, setup_operator: VoluxOperator):
        """
        Tests that an AttributeError is raised when attempting to remove a module
        that is not loaded.
        """
        vlx = setup_operator
        
        # 1. Setup: Create a module that is NOT loaded
        missing_module = create_mock_module(
            uuid_str="missing-uuid",
            name="GhostModule",
            attr_name="ghost_instance"
        )

        # 2. Action & Assertion: Expect AttributeError
        with pytest.raises(AttributeError) as excinfo:
            vlx.remove_module(missing_module)
        
        # Check the error message content
        assert "module 'GhostModule' not loaded!" in str(excinfo.value)
