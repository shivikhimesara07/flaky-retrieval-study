import pytest
from volux.operator import VoluxOperator

# --- Mocking necessary components ---
# We need a mock module object that satisfies the requirements of the method.

class MockModule:
    """A mock module object for testing VoluxOperator.remove_module."""
    def __init__(self, uuid, name, attr):
        self.UUID = uuid
        self._module_name = name
        self._module_attr = attr

# --- Test Class Setup ---

class Test_VoluxOperator_RemoveModule:
    """Tests for VoluxOperator.remove_module."""

    def setup_method(self):
        """Set up a fresh VoluxOperator instance before each test."""
        self.vlx = VoluxOperator()
        self.mock_module_1 = MockModule(
            uuid="uuid-1", name="module-1", attr="module_1_attr"
        )
        self.mock_module_2 = MockModule(
            uuid="uuid-2", name="module-2", attr="module_2_attr"
        )

    def test_remove_module_success(self):
        """
        Test that a module is successfully removed from the operator.
        Checks both the self.modules dict and the instance attributes.
        """
        # 1. Setup: Add the module to the operator (simulating self.modules[module.UUID] = module)
        # Note: The method relies on the module being in self.modules.values(),
        # but to fully simulate the state, we must populate the dictionary.
        self.vlx.modules[self.mock_module_1.UUID] = self.mock_module_1
        setattr(self.vlx, self.mock_module_1._module_attr, self.mock_module_1)

        # Pre-check state
        assert self.mock_module_1 in self.vlx.modules.values()
        assert hasattr(self.vlx, self.mock_module_1._module_attr)

        # 2. Execution: Remove the module
        self.vlx.remove_module(self.mock_module_1)

        # 3. Assertions: Check resulting state
        # Check if the module is removed from the internal dictionary
        assert self.mock_module_1.UUID not in self.vlx.modules
        # Check if the module attribute is removed from the operator instance
        assert not hasattr(self.vlx, self.mock_module_1._module_attr)

    def test_remove_module_missing_module(self):
        """
        Test that an AttributeError is raised if the module is not loaded.
        """
        # Create a module that was never added
        missing_module = MockModule(uuid="uuid-missing", name="missing", attr="missing_attr")

        # Ensure the module is not in the values (it shouldn't be)
        assert missing_module not in self.vlx.modules.values()

        # Execution and Assertion
        with pytest.raises(AttributeError) as excinfo:
            self.vlx.remove_module(missing_module)

        # Optional: Check the error message content
        expected_message = "module 'missing' not loaded!"
        assert expected_message in str(excinfo.value)

    def test_remove_module_handles_multiple_modules(self):
        """
        Test that removal of one module does not affect others.
        """
        # Setup: Load both modules
        self.vlx.modules[self.mock_module_1.UUID] = self.mock_module_1
        setattr(self.vlx, self.mock_module_1._module_attr, self.mock_module_1)

        self.vlx.modules[self.mock_module_2.UUID] = self.mock_module_2
        setattr(self.vlx, self.mock_module_2._module_attr, self.mock_module_2)

        # Execution: Remove Module 1
        self.vlx.remove_module(self.mock_module_1)

        # Assertions: Check Module 1 is gone
        assert self.mock_module_1.UUID not in self.vlx.modules
        assert not hasattr(self.vlx, self.mock_module_1._module_attr)

        # Assertions: Check Module 2 is still present
        assert self.mock_module_2.UUID in self.vlx.modules
        assert hasattr(self.vlx, self.mock_module_2._module_attr)
