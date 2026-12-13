import pytest
from unittest.mock import Mock, patch, call
import uuid

# --- Mocking Dependencies ---
# We need to mock the external environment required by VoluxOperator

class MockLogger:
    """Mock object to capture log calls."""
    def warning(self, message):
        self.warnings.append(message)

    def info(self, message):
        self.infos.append(message)

    def reset(self):
        pass

    @property
    def warnings(self):
        return self._warnings

    @property
    def infos(self):
        return self._infos

    def _warnings(self):
        return []

    def _infos(self):
        return []

# Mock Colorama
class MockColorama:
    class Fore:
        YELLOW = "YEL"
    class Green:
        GREEN = "GRN"
    class Style:
        RESET_ALL = "RES"

# Mock Core Modules
class MockVoluxModule:
    """Base class required for validation."""
    def __init__(self, uuid_val=None, module_name="test_module", module_attr="module_instance"):
        self.UUID = uuid_val if uuid_val is not None else uuid.uuid4()
        self._module_name = module_name
        self._module_attr = module_attr

    def validate_module(self):
        return True

    def _module_name(self):
        return self._module_name

    def _loaded(self):
        pass

class MockVoluxCore(MockVoluxModule):
    def __init__(self):
        super().__init__(module_name="core_module")
        self.UUID = uuid.UUID("11111111-1111-1111-1111-111111111111")

class MockVoluxCliPrint(MockVoluxModule):
    def __init__(self):
        super().__init__(module_name="cli_module")
        self.UUID = uuid.UUID("22222222-2222-2222-2222-222222222222")


# Mock Broker
class MockVoluxBroker:
    def __init__(self, operator):
        self.operator = operator

# --- Setup Class under Test ---

# We must define VoluxOperator structure here to allow testing the method
class VoluxOperator:
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker(self)
        # Initial setup calls in the real class are ignored for testing add_module isolation
        self.add_module(MockVoluxCore())
        self.connections = {}
        self.threads = []
        self.running = False

    def validate_module(self, module):
        # This method is crucial for the first check
        return isinstance(module, MockVoluxModule)

    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # The function under test (copying the logic)
        # Note: We are assuming 'log' and 'colorama' are available globally or mocked.

        # Mock the logging calls for the test environment
        log = MockLogger()
        colorama = MockColorama()

        if self.validate_module(module):  # if the object passed is a valid module

            if check_module_repeats is True:

                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):  # if this type of module is already in operator's modules

                    log.warning(
                        f"{colorama.Fore.YELLOW}a different instance of the module '{module._module_name}' is already loaded{colorama.Style.RESET_ALL}"
                    )

            if module.UUID in self.modules.keys():

                raise Exception(
                    f"this instance of module '{module._module_name}' is already loaded! [{colorama.Fore.GREEN}{module.UUID}{colorama.Style.RESET_ALL}]"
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

                if module._module_attr in dir(self):  # if attrbute already present
                    attribute_warning_string = f"{colorama.Fore.YELLOW}Warning: attribute '{module._module_name}' is already being used by operator{colorama.Style.RESET_ALL}"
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
                    f"module added: {module._module_name} [{colorama.Fore.GREEN}{module.UUID}{colorama.Style.RESET_ALL}]"
                )
                return module.UUID

        else:

            raise TypeError("module must be a subclass of VoluxModule")

# --- Pytest Fixtures and Tests ---

# Patch the logging and colorama globally for the tests
@patch('volux.operator.log', new=MockLogger())
@patch('volux.operator.colorama', new=MockColorama())
class TestVoluxOperatorAddModule:
    
    @pytest.fixture(autouse=True)
    def setup_operator(self):
        # Initialize the operator before each test
        # We must use the full definition here since the test environment is not the project
        from . import VoluxOperator, MockVoluxModule, MockVoluxCore, MockColorama, MockLogger
        self.vlx = VoluxOperator()
        # Clear the initial core module load if needed, although fixture handles re-init
        self.vlx.modules = {}
        self.vlx.permissions = {}
        self.vlx.broker = MockVoluxBroker(self.vlx)


    def test_successful_module_addition(self):
        """Tests successful addition of a new module."""
        module = MockVoluxModule()
        
        uuid_returned = self.vlx.add_module(module)

        # Assertions on return value
        assert uuid_returned == module.UUID
        
        # Assertions on internal state
        assert module.UUID in self.vlx.modules
        assert self.vlx.modules[module.UUID] is module
        assert self.vlx.permissions[module.UUID] == []
        
        # Assertions on module object modification
        assert module.broker is self.vlx.broker
        assert module.req_permissions == []

    def test_module_addition_with_permissions(self):
        """Tests that custom permissions are correctly applied and stored."""
        permissions = ["read:data", "write:log"]
        module = MockVoluxModule()
        
        self.vlx.add_module(module, req_permissions=permissions)
        
        assert module.req_permissions == permissions
        assert self.vlx.permissions[module.UUID] == permissions

    def test_module_addition_invalid_type(self):
        """Tests that non-module objects raise TypeError."""
        invalid_object = object()
        
        with pytest.raises(TypeError, match="module must be a subclass of VoluxModule"):
            self.vlx.add_module(invalid_object)

    def test_module_addition_duplicate_uuid(self):
        """Tests that adding a module with an existing UUID raises Exception."""
        
        # Module 1: The existing module
        module1 = MockVoluxModule(uuid_val=uuid.UUID("AAAAA"))
        self.vlx.add_module(module1)
        
        # Module 2: Identical UUID, different instance
        module2 = MockVoluxModule(uuid_val=uuid.UUID("AAAAA"))
        
        with pytest.raises(Exception) as excinfo:
            self.vlx.add_module(module2)
            
        assert "is already loaded" in str(excinfo.value)

    def test_module_addition_type_repeat_warning(self):
        """Tests that adding a module of an already loaded type logs a warning."""
        
        # Module 1 (Type A)
        type_a = MockVoluxModule(uuid_val=uuid.UUID("B1"))
        self.vlx.add_module(type_a)
        
        # Module 2 (Same Type A, different UUID)
        type_a_repeat = MockVoluxModule(uuid_val=uuid.UUID("B2"))
        
        self.vlx.add_module(type_a_repeat)
        
        # Check that the warning was logged
        assert len(self.vlx.log.warnings) == 1
        warning_message = self.vlx.log.warnings[0]
        assert "a different instance of the module 'test_module' is already loaded" in warning_message

    def test_module_addition_attribute_handling_no_overwrite(self):
        """Tests that when an attribute exists and overwrite=False, a warning is logged and the attribute is not modified."""
        
        # 1. Setup operator with an existing attribute
        self.vlx.module_instance = MockVoluxModule()
        
        # 2. Define module with the same attribute name
        module_new = MockVoluxModule(module_name="new_module", module_attr="module_instance")
        
        # 3. Add module without overwrite
        self.vlx.add_module(module_new, overwrite_attributes=False)
        
        # Assert warning logged
        assert len(self.vlx.log.warnings) == 1
        assert "skipping..." in self.vlx.log.warnings[0]
        
        # Assert the existing attribute still points to the original object
        assert self.vlx.module_instance is self.vlx.modules[list(self.vlx.modules.keys())[0]] # It should still be module 1

    def test_module_addition_attribute_handling_with_overwrite(self):
        """Tests that when an attribute exists and overwrite=True, the attribute is updated."""
        
        # 1. Setup operator with an existing attribute (Object A)
        module_original = MockVoluxModule()
        self.vlx.module_instance = module_original
        
        # 2. Define module with the same attribute name (Object B)
        module_new = MockVoluxModule(module_name="new_module", module_attr="module_instance")
        
        # 3. Add module allowing overwrite
        self.vlx.add_module(module_new, overwrite_attributes=True)
        
        # Assert warning logged
        assert len(self.vlx.log.warnings) == 1
        assert "overwriting..." in self.vlx.log.warnings[0]
        
        # Assert the attribute now points to the new object
        assert self.vlx.module_instance is module_new
        
    def test_module_addition_attribute_handling_no_existing_attribute(self):
        """Tests successful addition when the module's attribute is unique."""
        
        module = MockVoluxModule(module_attr="custom_instance")
        
        self.vlx.add_module(module)
        
        # Assert the attribute was set correctly
        assert hasattr(self.vlx, "custom_instance")
        assert self.vlx.custom_instance is module
        assert len(self.vlx.log.warnings) == 0
