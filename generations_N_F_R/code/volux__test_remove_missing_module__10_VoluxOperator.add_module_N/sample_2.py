import pytest
from unittest.mock import MagicMock, patch
import sys
import colorama

# --- Mocking the necessary dependencies ---
# Since we don't have the actual project structure, we must stub the dependencies
# to make the code runnable and testable.

# Set up dummy logging and colorama environment
class MockLog:
    def info(self, message):
        pass
    def warning(self, message):
        pass
    def error(self, message):
        pass

log = MockLog()

class MockVoluxBroker:
    def __init__(self, operator):
        self.operator = operator

class MockVoluxModule:
    def __init__(self, uuid, name, attr_name=""):
        self.UUID = uuid
        self._module_name = name
        self._module_attr = attr_name
        self.broker = None
        self.req_permissions = []
        self.is_loaded = False

    def _loaded(self):
        self.is_loaded = True

    def __repr__(self):
        return f"<MockVoluxModule {self.UUID}>"

class VoluxOperator:
    # Recreating the class structure from the prompt for testing purposes
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker(self)
        # Note: The original code calls add_module here, which complicates testing the constructor state.
        # We will manually initialize the state before testing the method.
        self.connections = {}
        self.threads = []
        self.running = False

    # A minimal implementation of validate_module required by the target method
    def validate_module(self, module):
        # In a real scenario, this checks inheritance. For testing, we assume it passes if it's a MockVoluxModule
        return isinstance(module, MockVoluxModule)

    # The function under test
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # Start of the function under test
        if self.validate_module(
            module
        ):  # if the object passed is a valid module

            if check_module_repeats is True:

                # We must simulate the type check logic based on the mock objects
                # We need a way to check if types are the same.
                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):  # if this type of module is already in operator's modules

                    # Simulate the logging (we capture this in tests)
                    log.warning(
                        "{}a different instance of the module '{}' is already loaded{}".format(
                            colorama.Fore.YELLOW,
                            module._module_name,
                            colorama.Style.RESET_ALL,
                        )
                    )

            if module.UUID in self.modules.keys():

                raise Exception(
                    "this instance of module '{}' is already loaded! [{}{}{}]".format(
                        module._module_name,
                        colorama.Fore.GREEN,
                        module.UUID,
                        colorama.Style.RESET_ALL,
                    )
                )

            else:

                setattr(module, "broker", self.broker)  # add broker to module
                setattr(
                    module, "req_permissions", req_permissions
                )  # add broker to module
                self.modules.update(
                    {module.UUID: module}
                )  # add module to operator
                self.permissions.update({module.UUID: req_permissions})

                # Check if the attribute name specified in the module exists on the operator
                if module._module_attr in dir(
                    self
                ):  # if attrbute already present
                    attribute_warning_string = "{}Warning: attribute '{}' is already being used by operator{}".format(
                        colorama.Fore.YELLOW,
                        module._module_name,
                        colorama.Style.RESET_ALL,
                    )
                    if overwrite_attributes is False:
                        log.warning(attribute_warning_string + ", skipping...")
                    elif overwrite_attributes is True:
                        log.warning(
                            attribute_warning_string + ", overwriting..."
                        )
                        setattr(self, module._module_attr, module)
                else:
                    setattr(self, module._module_attr, module)

                module._loaded()  # call module's method for when it's finished being loaded
                log.info(
                    "module added: {name} [{color}{UUID}{reset}]".format(
                        name=module._module_name,
                        color=colorama.Fore.GREEN,
                        UUID=module.UUID,
                        reset=colorama.Style.RESET_ALL,
                    )
                )
                return module.UUID

        else:

            raise TypeError("module must be a subclass of VoluxModule")

# --- Test Suite ---

@pytest.fixture
def operator():
    """Fixture to provide a clean VoluxOperator instance."""
    op = VoluxOperator()
    # Ensure the initial state is clean for testing purposes
    op.modules = {}
    op.permissions = {}
    return op

@pytest.fixture
def mock_module():
    """Fixture to provide a standard mock module."""
    return MockVoluxModule(uuid="test-uuid-123", name="TestModule", attr_name="test_module_attr")


def test_add_module_success_new_module(operator, mock_module):
    """Test case where a new module is successfully added."""
    uuid = operator.add_module(mock_module, req_permissions=["READ"])

    assert uuid == "test-uuid-123"
    assert mock_module.is_loaded is True
    assert operator.modules[uuid] is mock_module
    assert operator.permissions[uuid] == ["READ"]
    assert getattr(operator, "test_module_attr") is mock_module


def test_add_module_failure_invalid_module_type(operator):
    """Test case where the input object is not a subclass of VoluxModule."""
    invalid_module = object()
    with pytest.raises(TypeError) as excinfo:
        operator.add_module(invalid_module)
    assert "module must be a subclass of VoluxModule" in str(excinfo.value)


def test_add_module_failure_instance_already_loaded(operator, mock_module):
    """Test case where a module with the same UUID is already present."""
    # 1. Load the module successfully
    operator.add_module(mock_module)
    
    # 2. Try to load a second module with the same UUID
    duplicate_module = MockVoluxModule(uuid="test-uuid-123", name="DuplicateTest")

    with pytest.raises(Exception) as excinfo:
        operator.add_module(duplicate_module)

    assert "this instance of module 'DuplicateTest' is already loaded!" in str(excinfo.value)


@patch('builtins.dir', return_value=["test_module_attr", "other_attr"])
def test_add_module_attribute_creation(mock_dir, operator, mock_module):
    """Test case where the operator uses the module's specified attribute name, and it doesn't exist yet."""
    
    # The mock_module fixture has attr_name="test_module_attr"
    uuid = operator.add_module(mock_module)
    
    # Check if the attribute was set on the operator instance
    assert hasattr(operator, "test_module_attr")
    assert getattr(operator, "test_module_attr") is mock_module


@patch('builtins.dir', return_value=["test_module_attr"])
@patch('volux.operator.log') # Mock the logger
def test_add_module_attribute_overwrite_success(mock_log, mock_dir, operator, mock_module):
    """Test case where the module's attribute name already exists, and overwrite_attributes=True."""
    
    # Pre-load a dummy module to set the attribute
    existing_module = MockVoluxModule(uuid="existing-uuid", name="ExistingModule", attr_name="test_module_attr")
    setattr(operator, "test_module_attr", existing_module)

    # Add the new module, requesting overwrite
    uuid = operator.add_module(
        mock_module, 
        req_permissions=[], 
        overwrite_attributes=True
    )

    assert uuid == "test-uuid-123"
    # Check that the attribute is now pointing to the NEW module
    assert getattr(operator, "test_module_attr") is mock_module
    # Check that the warning about overwriting was logged
    mock_log.warning.assert_called()


@patch('builtins.dir', return_value=["test_module_attr"])
@patch('volux.operator.log') # Mock the logger
def test_add_module_attribute_overwrite_skip(mock_log, mock_dir, operator, mock_module):
    """Test case where the module's attribute name already exists, and overwrite_attributes=False."""
    
    # Pre-load a dummy module to set the attribute
    existing_module = MockVoluxModule(uuid="existing-uuid", name="ExistingModule", attr_name="test_module_attr")
    setattr(operator, "test_module_attr", existing_module)

    # Add the new module, requesting NOT to overwrite
    uuid = operator.add_module(
        mock_module, 
        req_permissions=[], 
        overwrite_attributes=False
    )

    assert uuid == "test-uuid-123"
    # Check that the attribute is STILL pointing to the OLD module
    assert getattr(operator, "test_module_attr") is existing_module
    # Check that the warning about skipping was logged
    mock_log.warning.assert_called()


# --- Type Repeat Check Logic ---
# Note: This check is tricky because Python's `type()` is used. 
# We must ensure that two modules of the exact same class type trigger the warning.

@pytest.fixture
def operator_with_module_type(operator):
    """Setup operator with one module to check type repeat logic."""
    module1 = MockVoluxModule(uuid="M1", name="TypeA")
    operator.add_module(module1)
    return operator, module1

@patch('volux.operator.log')
def test_add_module_type_repeat_warning(mock_log, operator_with_module_type):
    """Test case where a module of the same type is added, triggering a warning."""
    operator, module1 = operator_with_module_type
    
    # Create a second module using the same class type (MockVoluxModule)
    module2 = MockVoluxModule(uuid="M2", name="TypeA_Duplicate")

    # Since M2 has a different UUID, the instance check passes. 
    # The type check should trigger a warning.
    uuid = operator.add_module(module2)

    assert uuid == "M2"
    # Check that the warning was issued
    mock_log.warning.assert_called()
    
    # Check that both modules were successfully added
    assert len(operator.modules) == 2
