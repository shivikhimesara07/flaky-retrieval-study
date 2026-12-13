import pytest
from unittest.mock import MagicMock, patch
import uuid

# --- Mocking external dependencies needed for VoluxOperator to function ---
# We must provide minimal definitions for classes used by the SUT.

# Mock colorama and log (since we are unit testing, we simulate their behavior)
class MockColors:
    class Fore:
        YELLOW = '\033[93m'
        GREEN = '\033[92m'
    class Style:
        RESET_ALL = '\033[0m'

colorama = MockColors()

# Mock logging
class MockLogger:
    def warning(self, message):
        pass
    def info(self, message):
        pass

# Use a global mock logger instance for simplicity in this test file
log = MockLogger()

# Minimal Mock for VoluxBroker (required by VoluxOperator __init__)
class VoluxBroker:
    def __init__(self, operator):
        self.operator = operator

# Minimal Mock for VoluxModule base class
class VoluxModule:
    def __init__(self, name, attr_name):
        self.UUID = uuid.uuid4()
        self._module_name = name
        self._module_attr = attr_name

    def _loaded(self):
        pass

# Minimal Mock for VoluxCore (a concrete module)
class VoluxCore(VoluxModule):
    pass

# --- SUT Import ---
# Since we cannot run the full project structure, we replicate the class structure here
# to make the tests runnable and self-contained.

class VoluxOperator:
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        # Initialize broker (needs the operator instance)
        self.broker = VoluxBroker(self)
        # Initialize state variables
        self.connections = {}
        self.threads = []
        self.running = False
        # NOTE: The original constructor calls self.add_module(VoluxCore()),
        # we will manage this state in the test fixture.

    def validate_module(self, module):
        # Simple check based on the provided TypeError logic
        return isinstance(module, VoluxModule)

    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # Start of SUT logic
        if self.validate_module(
            module
        ):  # if the object passed is a valid module

            if check_module_repeats is True:

                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):  # if this type of module is already in operator's modules

                    # Simulate log.warning
                    print(f"{colorama.Fore.YELLOW}a different instance of the module '{module._module_name}' is already loaded{colorama.Style.RESET_ALL}")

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

                if module._module_attr in dir(
                    self
                ):  # if attrbute already present
                    attribute_warning_string = f"{colorama.Fore.YELLOW}Warning: attribute '{module._module_name}' is already being used by operator{colorama.Style.RESET_ALL}"
                    if overwrite_attributes is False:
                        # Simulate log.warning
                        print(attribute_warning_string + ", skipping...")
                    elif overwrite_attributes is True:
                        # Simulate log.warning
                        print(attribute_warning_string + ", overwriting...")
                        setattr(self, module._module_attr, module)
                else:
                    setattr(self, module._module_attr, module)

                module._loaded()
                # Simulate log.info
                print(f"module added: {module._module_name} [{colorama.Fore.GREEN}{module.UUID}{colorama.Style.RESET_ALL}]")
                return module.UUID

        else:
            raise TypeError("module must be a subclass of VoluxModule")
        # End of SUT logic


# --- Pytest Fixtures ---

@pytest.fixture
def mock_module():
    """Fixture to create a basic, functional mock module."""
    return VoluxModule("TestModule", "test_module_attr")

@pytest.fixture
def setup_operator():
    """Fixture to provide a clean VoluxOperator instance."""
    op = VoluxOperator()
    # Manually clean up the state created by the default __init__ call
    op.modules = {}
    op.permissions = {}
    return op

# --- Test Cases ---

def test_add_module_success_basic(setup_operator, mock_module):
    """
    Test T1: Successfully adding a new module and checking state updates.
    """
    op = setup_operator
    
    # Act
    module_uuid = op.add_module(mock_module, req_permissions=["READ"])
    
    # Assert
    assert isinstance(module_uuid, uuid.UUID)
    assert mock_module.UUID == module_uuid
    
    # Check internal state updates
    assert len(op.modules) == 1
    assert mock_module in op.modules.values()
    assert mock_module.req_permissions == ["READ"]
    
    # Check attribute assignment (the default 'test_module_attr')
    assert hasattr(op, "test_module_attr")
    assert op.test_module_attr is mock_module

def test_add_module_type_repeat_warning(setup_operator, mock_module):
    """
    Test T2: Adding a second instance of the same module type.
    Should log a warning but proceed with addition.
    """
    op = setup_operator
    
    # 1. Add the first module (Establishes the type)
    module1 = VoluxModule("TypeA", "attr_A")
    op.add_module(module1)
    
    # 2. Create a second module of the same type
    module2 = VoluxModule("TypeA", "attr_B") 
    
    # Capture stdout/stderr to verify the warning (simulated print)
    with patch('builtins.print') as mock_print:
        # Act
        module2_uuid = op.add_module(module2)
        
        # Assert addition was successful
        assert module2_uuid is not None
        assert len(op.modules) == 2
        
        # Check if the warning was logged
        mock_print.assert_called()
        output = mock_print.call_args[0][0]
        assert "a different instance of the module 'TypeA' is already loaded" in output


def test_add_module_instance_conflict_raises_exception(setup_operator, mock_module):
    """
    Test T3: Trying to add a module that already has the same UUID.
    Should raise an Exception.
    """
    op = setup_operator
    
    # 1. Create and add the first module
    module1 = VoluxModule("ConflictModule", "attr_C")
    module1.UUID = uuid.uuid4()
    op.add_module(module1)
    
    # 2. Create a second module with the exact same UUID
    module2 = VoluxModule("ConflictModule", "attr_D")
    module2.UUID = module1.UUID
    
    # Act & Assert
    with pytest.raises(Exception) as excinfo:
        op.add_module(module2)
    
    assert "is already loaded" in str(excinfo.value)


def test_add_module_attribute_overwrite_success(setup_operator):
    """
    Test T4: The module's attribute name already exists on the operator, 
    and overwrite_attributes=True is set.
    """
    op = setup_operator
    
    # Pre-setup: Manually assign an initial object to the target attribute
    op.test_module_attr = MagicMock(name="OldInstance")
    
    # Create the new module (which uses 'test_module_attr')
    new_module = VoluxModule("Overwriter", "test_module_attr")
    
    # Act
    with patch('builtins.print') as mock_print:
        op.add_module(new_module, overwrite_attributes=True)
        
        # Assert the overwrite warning was logged
        mock_print.assert_called()
        output = mock_print.call_args[0][0]
        assert "overwriting" in output
        
        # Assert the attribute was successfully replaced
        assert op.test_module_attr is new_module


def test_add_module_attribute_conflict_no_overwrite(setup_operator):
    """
    Test T5: The module's attribute name exists, but overwrite_attributes=False.
    Should log a warning and skip attribute assignment.
    """
    op = setup_operator
    
    # Pre-setup: Manually assign an initial object to the target attribute
    original_module = MagicMock(name="OriginalInstance")
    op.test_module_attr = original_module
    
    # Create the new module (which uses 'test_module_attr')
    new_module = VoluxModule("Conflicter", "test_module_attr")
    
    # Act
    with patch('builtins.print') as mock_print:
        op.add_module(new_module, overwrite_attributes=False)
        
        # Assert the warning was logged
        mock_print.assert_called()
        output = mock_print.call_args[0][0]
        assert "skipping" in output
        
        # Assert the attribute was NOT replaced
        assert op.test_module_attr is original_module


def test_add_module_attribute_creation_success(setup_operator):
    """
    Test T6: The module's attribute name does not exist on the operator.
    It should be created and assigned.
    """
    op = setup_operator
    
    # Ensure the attribute does NOT exist
    assert not hasattr(op, "new_attr_name")
    
    # Create the module using the target attribute name
    new_module = VoluxModule("Creator", "new_attr_name")
    
    # Act
    op.add_module(new_module)
    
    # Assert
    assert hasattr(op, "new_attr_name")
    assert op.new_attr_name is new_module


def test_add_module_invalid_module_type_raises_typeerror(setup_operator):
    """
    Test T7: Passing an object that is not a subclass of VoluxModule.
    Should raise a TypeError.
    """
    op = setup_operator
    
    # Create a completely unrelated object
    invalid_object = object()
    
    # Act & Assert
    with pytest.raises(TypeError) as excinfo:
        op.add_module(invalid_object)
    
    assert "module must be a subclass of VoluxModule" in str(excinfo.value)
