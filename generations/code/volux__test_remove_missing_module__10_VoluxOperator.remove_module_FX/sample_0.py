import pytest
from unittest.mock import MagicMock
from volux.operator import VoluxOperator

# --- Mock Setup ---

# Mock Module class to simulate real modules
class MockModule:
    def __init__(self, uuid_val, name, attr_name):
        self.UUID = uuid_val
        self._module_name = name
        self._module_attr = attr_name

# --- Test Class ---

class TestVoluxOperatorRemoveModule:
    """
    Tests for VoluxOperator.remove_module
    """

    def setup_method(self):
        # Initialize a fresh operator for each test
        self.vlx = VoluxOperator()

    def test_remove_module_success(self):
        """
        Test that a module is successfully removed when it exists.
        Checks module dictionary cleanup and attribute removal.
        """
        # 1. Define the module
        module_uuid = "test_uuid_1"
        module_attr_name = "module_attr_1"
        module_to_remove = MockModule(module_uuid, "test_name", module_attr_name)

        # 2. Simulate adding the module (setting up the state)
        self.vlx.modules[module_uuid] = module_to_remove
        setattr(self.vlx, module_attr_name, module_to_remove)

        # Assert initial state
        assert module_to_remove in self.vlx.modules.values()
        assert hasattr(self.vlx, module_attr_name)

        # 3. Execute the method under test
        self.vlx.remove_module(module_to_remove)

        # 4. Assert final state
        # Check if the module was removed from the dictionary
        assert module_uuid not in self.vlx.modules
        # Check if the attribute was removed from the instance
        assert not hasattr(self.vlx, module_attr_name)

    def test_remove_module_missing_raises_attributeerror(self):
        """
        Test that an AttributeError is raised if the module is not loaded.
        """
        # 1. Define a module that was never added
        missing_module = MockModule("non_existent_uuid", "missing_name", "dummy_attr")

        # 2. Execute and assert exception
        with pytest.raises(AttributeError) as excinfo:
            self.vlx.remove_module(missing_module)

        # Check if the error message is correct
        assert "module 'missing_name' not loaded!" in str(excinfo.value)

    def test_remove_module_multiple_modules(self):
        """
        Test removal while other modules are present.
        """
        # Setup Module A (to be removed)
        module_a = MockModule("uuid_a", "name_a", "attr_a")
        self.vlx.modules["uuid_a"] = module_a
        setattr(self.vlx, "attr_a", module_a)

        # Setup Module B (to remain)
        module_b = MockModule("uuid_b", "name_b", "attr_b")
        self.vlx.modules["uuid_b"] = module_b
        setattr(self.vlx, "attr_b", module_b)

        # Execute removal of A
        self.vlx.remove_module(module_a)

        # Assert A is gone
        assert "uuid_a" not in self.vlx.modules
        assert not hasattr(self.vlx, "attr_a")

        # Assert B remains
        assert "uuid_b" in self.vlx.modules
        assert hasattr(self.vlx, "attr_b")
