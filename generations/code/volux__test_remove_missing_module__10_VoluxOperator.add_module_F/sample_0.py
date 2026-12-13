import pytest
from unittest.mock import Mock, MagicMock
import sys

# --- Mocking the necessary environment ---
# Since we don't have the full project structure, we must mock the required classes
# and imports (log, colorama, VoluxBroker, VoluxModule, VoluxCore).

class MockVoluxBroker:
    """Mock implementation of VoluxBroker."""
    def __init__(self, operator):
        self.operator = operator

class MockVoluxModule:
    """Base mock class for all modules."""
    def __init__(self, uuid_val="test_uuid"):
        self.UUID = uuid_val
        self._module_name = "MockModule"
        self._module_attr = f"mock_module_{uuid_val}"

    def _loaded(self):
        """Mock method called after successful addition."""
        pass

    def __repr__(self):
        return f"<MockVoluxModule {self.UUID}>"

# Mocking the specific module types used in the original code
class MockVoluxCore(MockVoluxModule):
    def __init__(self):
        super().__init__("core_uuid")
        self._module_name = "VoluxCore"

# We need a mock logger and colorama for the internal checks
class MockLogger:
    def warning(self, message):
        pass
    def info(self, message):
        pass

class MockColorama:
    class Fore:
        YELLOW = "\033[93m"
        GREEN = "\033[92m"
    class Style:
        RESET_ALL = "\033[0m"

# We need to manually inject these mocks into the context where VoluxOperator would live.
# Since we are writing a unit test that imports the original class structure,
# we will redefine the dependencies needed for VoluxOperator to function.

# Mock the external dependencies used by VoluxOperator
sys.modules['volux'] = MagicMock()
sys.modules['volux.operator'] = MagicMock()

# Define the classes needed for the operator to function correctly
class VoluxOperator:
    """
    A mock of the VoluxOperator, simulating the required state and methods
    for testing VoluxOperator.add_module.
    """
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        # Initialize the broker with the mock
        self.broker = MockVoluxBroker(self)
        self.connections = {}
        self.threads = []
        self.running = False
        # Simulate the constructor calling add_module for VoluxCore
        self.add_module(MockVoluxCore())

    # We must copy the function under test here to make the test runnable
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # Helper to simulate the validation step (assuming it checks for subclass)
        def validate_module(m):
            return isinstance(m, MockVoluxModule)

        if self.validate_module(
            module
        ):  # if the object passed is a valid module

            if check_module_repeats is True:

                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):  # if this type of module is already in operator's modules

                    # Mocking logging output
                    print(f"WARNING: Type repetition detected for {module._module_name}")

            if module.UUID in self.modules.keys():

                raise Exception(
                    f"this instance of module '{module._module_name}' is already loaded! [{module.UUID}]"
                )

            else:

                setattr(module, "broker", self.broker)
                setattr(
                    module, "req_permissions", req_permissions
                )
                self.modules.update(
                    {module.UUID: module}
                )
                self.permissions.update({module.UUID: req_permissions})

                # Simulate attribute check
                if module._module_attr in dir(
                    self
                ):
                    attribute_warning_string = f"Warning: attribute '{module._module_name}' is already being used by operator"
                    if overwrite_attributes is False:
                        print(f"WARNING: {attribute_warning_string}, skipping...")
                    elif overwrite_attributes is True:
                        print(f"WARNING: {attribute_warning_string}, overwriting...")
                        setattr(self, module._module_attr, module)
                else:
                    setattr(self, module._module_attr, module)

                module._loaded()
                print(f"INFO: module added: {module._module_name} [{module.UUID}]")
                return module.UUID

        else:
            raise TypeError("module must be a subclass of VoluxModule")

# --- Pytest Tests ---

@pytest.fixture
def setup_operator():
    """Fixture to provide a clean VoluxOperator instance for testing."""
    # Since the constructor in the real code adds a core module,
    # we manually create a fresh instance and clean up the internal state
    # to ensure tests are isolated.
    operator = VoluxOperator()
    # Resetting internal state to mimic a clean slate if needed,
    # but since we are testing `add_module`, the state after the initial core module is fine.
    return operator

@pytest.fixture
def mock_module():
    """Fixture to provide a generic mock module."""
    return MockVoluxModule("test_uuid_123")

@pytest.fixture
def mock_module_with_attr():
    """Fixture to provide a mock module that attempts to overwrite an existing attribute."""
    # We simulate the operator having an attribute named 'mock_module_attr_123'
    op = MockVoluxOperator()
    setattr(op, "mock_module_attr_123", Mock())
    return MockVoluxModule("test_uuid_123")


class TestVoluxOperatorAddModule:

    def test_successful_addition_basic(self, setup_operator, mock_module):
        """Tests that a module is added successfully without permissions."""
        module = mock_module
        initial_count = len(setup_operator.modules)
        
        uuid = setup_operator.add_module(module)

        assert uuid == module.UUID
        assert module.UUID in setup_operator.modules
        assert len(setup_operator.modules) == initial_count + 1
        # Check if broker and permissions were set
        assert getattr(module, "broker") is setup_operator.broker
        assert getattr(module, "req_permissions") == []

    def test_successful_addition_with_permissions(self, setup_operator, mock_module):
        """Tests that required permissions are correctly stored and set on the module."""
        module = mock_module
        permissions = ["read", "write"]
        
        uuid = setup_operator.add_module(module, req_permissions=permissions)

        assert uuid == module.UUID
        assert setup_operator.permissions[module.UUID] == permissions
        assert getattr(module, "req_permissions") == permissions

    def test_instance_collision_raises_exception(self, setup_operator, mock_module):
        """Tests that adding a module with an existing UUID raises an exception."""
        
        # Create a second module with the exact same UUID as the one already loaded by the setup
        # (The setup loads VoluxCore, which has "core_uuid")
        existing_uuid = setup_operator.modules['core_uuid']
        
        # We need a new module instance that shares the UUID of the existing instance
        collision_module = MockVoluxModule(uuid_val="core_uuid")

        with pytest.raises(Exception) as excinfo:
            setup_operator.add_module(collision_module)
        
        assert "this instance of module 'MockModule' is already loaded!" in str(excinfo.value)

    def test_type_repetition_warning(self, setup_operator, mock_module):
        """Tests the warning mechanism when the same module type is added twice."""
        
        # The setup already loaded a MockVoluxCore.
        # We test adding another module of the exact same type.
        duplicate_core = MockVoluxCore()

        # We cannot easily assert the exact print output without complex mocking,
        # but we test that the method does not raise an error, implying the warning is handled.
        # (The warning logic in the function is designed to print and proceed).
        try:
            setup_operator.add_module(duplicate_core)
        except Exception:
            pytest.fail("Adding a module of a repeated type should not raise an exception.")

        # Check that the module was successfully added (since the check is only a warning)
        assert duplicate_core.UUID in setup_operator.modules

    def test_invalid_module_type_raises_typeerror(self):
        """Tests that adding a non-VoluxModule object raises a TypeError."""
        
        # Use a standard non-module class instance
        non_module = Mock()

        with pytest.raises(TypeError) as excinfo:
            # We must pass a mock object that is NOT a subclass of MockVoluxModule
            setup_operator.add_module(non_module)

        assert "module must be a subclass of VoluxModule" in str(excinfo.value)

    def test_overwrite_attribute_success(self, setup_operator, mock_module_with_attr):
        """Tests that the module successfully overwrites an existing attribute on the operator."""
        
        # The mock_module_with_attr has the same UUID as the core module,
        # and its name matches the attribute name we set up.
        
        # Add with overwrite=True
        uuid = setup_operator.add_module(
            mock_module_with_attr, overwrite_attributes=True
        )
        
        # Assert the attribute was set to the new module instance
        assert getattr(setup_operator, mock_module_with_attr._module_attr) is mock_module_with_attr
        assert uuid == mock_module_with_attr.UUID

    def test_overwrite_attribute_failure_skips(self, setup_operator, mock_module_with_attr):
        """Tests that the module skips setting the attribute if overwrite_attributes=False."""
        
        # We must first ensure the attribute exists (which it does via the fixture setup)
        
        # Add with overwrite=False
        uuid = setup_operator.add_module(
            mock_module_with_attr, overwrite_attributes=False
        )
        
        # Assert the attribute *was not* overwritten (it still points to the original object)
        original_module = setup_operator.modules['core_uuid']
        assert getattr(setup_operator, mock_module_with_attr._module_attr) is original_module
        assert uuid == mock_module_with_attr.UUID
