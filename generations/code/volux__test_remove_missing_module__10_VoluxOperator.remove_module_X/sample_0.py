import pytest
from unittest.mock import MagicMock
# Assuming volux.operator is accessible, mirroring the structure provided
# Since we are writing tests and need to mock dependencies, we define the necessary mocks/structure
# In a real project, we would use 'from volux.operator import VoluxOperator'

# Mocking the class structure needed for the test to run
class MockVoluxBroker:
    def __init__(self, op):
        pass

class VoluxCore:
    def __init__(self):
        self.UUID = "core-uuid"
        self._module_name = "core"
        self._module_attr = "core_handle"

class VoluxOperator:
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker(self)
        self.add_module(VoluxCore())
        self.connections = {}
        self.threads = []
        self.running = False

    def add_module(self, module):
        # Mocking add_module behavior for setup
        self.modules[module.UUID] = module
        return module.UUID

    def remove_module(self, module):
        if module in self.modules.values():
            del self.modules[module.UUID]
            # Ensure the attribute exists before deleting it for the successful path
            if hasattr(self, module._module_attr):
                delattr(self, module._module_attr)
            else:
                 # Handle case where attribute might already be gone, though unlikely in normal flow
                 pass
        else:
            raise AttributeError(
                "module '{}' not loaded!".format(module._module_name)
            )

class Test_operator_remove_module:
    @pytest.fixture
    def operator(self):
        # Use a fresh instance for each test
        op = VoluxOperator()
        return op

    def test_remove_module_success(self, operator):
        # 1. Setup: Add a new module
        module_to_remove = MagicMock()
        module_to_remove.UUID = "test-uuid"
        module_to_remove._module_name = "test"
        module_to_remove._module_attr = "test_handle"

        # Manually add the module to the operator's internal state
        operator.modules[module_to_remove.UUID] = module_to_remove
        # Ensure the attribute exists on the operator before removal
        setattr(operator, "test_handle", "some_value")

        # 2. Execution
        operator.remove_module(module_to_remove)

        # 3. Assertions
        # Check if the module is removed from the internal list/dictionary values
        assert module_to_remove not in operator.modules.values()
        # Check if the attribute was deleted from the operator instance
        assert not hasattr(operator, "test_handle")
        # Check if the module dictionary entry was deleted
        assert module_to_remove.UUID not in operator.modules

    def test_remove_module_missing_module(self, operator):
        # 1. Setup: A module that was never added
        missing_module = MagicMock()
        missing_module.UUID = "missing-uuid"
        missing_module._module_name = "missing"

        # 2. Execution & Assertion: Expect AttributeError
        with pytest.raises(AttributeError) as excinfo:
            operator.remove_module(missing_module)

        # Check the error message content
        assert "module 'missing' not loaded!" in str(excinfo.value)

    def test_remove_module_already_removed(self, operator):
        # 1. Setup: Add a module, then remove it
        module_to_remove = MagicMock()
        module_to_remove.UUID = "already-removed"
        module_to_remove._module_name = "test"
        module_to_remove._module_attr = "test_handle"

        operator.modules[module_to_remove.UUID] = module_to_remove
        setattr(operator, "test_handle", "some_value")

        operator.remove_module(module_to_remove)

        # 2. Execution & Assertion: Attempt to remove it again
        with pytest.raises(AttributeError) as excinfo:
            operator.remove_module(module_to_remove)

        assert "module 'test' not loaded!" in str(excinfo.value)
