import pytest
from unittest.mock import MagicMock, patch
import uuid

# Assume standard imports for the project structure
# We simulate the environment imports here
class MockVoluxBroker:
    pass

class MockVoluxModule:
    def __init__(self, uuid_val, module_name, attr_name):
        self.UUID = uuid_val
        self._module_name = module_name
        self._module_attr = attr_name

    def _loaded(self):
        pass

# Replicate the environment necessary for VoluxOperator
# We need to redefine the necessary classes/mocks before VoluxOperator definition
# In a real project, these would be imported from volux.*

class VoluxOperator:
    def __init__(self):
        # Mock dependencies used in the original class
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker()
        # Setup initial state as per the original constructor
        # We use a placeholder module for initialization
        class VoluxCore(MockVoluxModule):
            def __init__(self):
                super().__init__(uuid.uuid4(), "VoluxCore", "core_module")
        
        self.add_module(VoluxCore())
        self.connections = {}
        self.threads = []
        self.running = False

    # The method under test
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # Mocking external dependencies used inside the method
        import logging
        import colorama
        log = logging.getLogger(__name__)

        # Mock validation function (since it's not provided)
        def validate_module(mod):
            return isinstance(mod, MockVoluxModule)

        if validate_module(module):  # if the object passed is a valid module

            if check_module_repeats is True:

                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):  # if this type of module is already in operator's modules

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

# --- Test Setup ---

@pytest.fixture
def vlx():
    """Fixture for a fresh VoluxOperator instance."""
    return VoluxOperator()

@pytest.fixture
def mock_module():
    """Fixture for a standard, valid mock module."""
    return MockVoluxModule(
        uuid.uuid4(),
        "TestModule",
        "test_module_attr"
    )

class TestVoluxOperatorAddModule:

    # --- Basic Success Cases ---

    def test_add_module_success(self, vlx, mock_module):
        """Tests successful addition of a new module."""
        module_uuid = vlx.add_module(mock_module)

        assert module_uuid == mock_module.UUID
        assert mock_module in vlx.modules.values()
        assert getattr(vlx, "test_module_attr") is mock_module
        assert mock_module.req_permissions == []

    def test_add_module_with_permissions(self, vlx, mock_module):
        """Tests successful addition while passing required permissions."""
        permissions = ["read", "write"]
        module_uuid = vlx.add_module(mock_module, req_permissions=permissions)

        assert module_uuid == mock_module.UUID
        assert vlx.permissions[mock_module.UUID] == permissions

    # --- Failure Cases ---

    def test_add_module_validation_failure(self, vlx):
        """Tests that passing a non-VoluxModule raises TypeError."""
        class InvalidModule:
            pass
        
        with pytest.raises(TypeError) as excinfo:
            vlx.add_module(InvalidModule())
        assert "module must be a subclass of VoluxModule" in str(excinfo.value)

    def test_add_module_uuid_conflict(self, vlx, mock_module):
        """Tests that adding a module with an existing UUID raises an Exception."""
        
        # 1. Get the UUID of the module already loaded by the constructor (VoluxCore)
        existing_module = next(iter(vlx.modules.values()))
        existing_uuid = existing_module.UUID

        # 2. Create a new module instance but manually assign the existing UUID
        uuid_clash_module = MockVoluxModule(
            existing_uuid, 
            "ClashingModule", 
            "clash_attr"
        )

        with pytest.raises(Exception) as excinfo:
            vlx.add_module(uuid_clash_module)
        
        # Check if the error message contains the necessary information
        assert "is already loaded!" in str(excinfo.value)
        assert "ClashingModule" in str(excinfo.value)

    # --- Repeat/Type Checking Cases ---

    def test_add_module_type_repeat_warning_and_success(self, vlx, mock_module):
        """
        Tests that when check_module_repeats=True (default), adding a module of
        the same type logs a warning but still succeeds.
        """
        # Get the type of the module already loaded by the constructor
        core_module_type = type(next(iter(vlx.modules.values())))
        
        # Create a new instance of the same type
        repeat_module = MockVoluxModule(uuid.uuid4(), "RepeatModule", "repeat_attr")
        repeat_module.__class__ = core_module_type # Force type match

        with patch('logging.Logger.warning') as mock_log_warning:
            module_uuid = vlx.add_module(repeat_module)
            
            assert module_uuid == repeat_module.UUID
            assert repeat_module in vlx.modules.values()
            
            # Verify that the warning was logged
            mock_log_warning.assert_called_once()

    def test_add_module_type_repeat_ignored_if_disabled(self, vlx, mock_module):
        """
        Tests that when check_module_repeats=False, adding a module of the same
        type proceeds without logging a warning.
        """
        core_module_type = type(next(iter(vlx.modules.values())))
        
        repeat_module = MockVoluxModule(uuid.uuid4(), "RepeatModule", "repeat_attr")
        repeat_module.__class__ = core_module_type

        with patch('logging.Logger.warning') as mock_log_warning:
            module_uuid = vlx.add_module(
                repeat_module, 
                check_module_repeats=False
            )
            
            assert module_uuid == repeat_module.UUID
            assert repeat_module in vlx.modules.values()
            
            # Verify that the warning was NOT logged
            mock_log_warning.assert_not_called()

    # --- Attribute Handling Cases ---
    
    def test_add_module_sets_new_attribute(self, vlx, mock_module):
        """Tests that if no attribute exists on VoluxOperator, it is set."""
        # The mock_module's attribute name 'test_module_attr' does not exist on vlx initially.
        
        module_uuid = vlx.add_module(mock_module)
        
        # Check if the attribute was set on the operator instance
        assert hasattr(vlx, "test_module_attr")
        assert getattr(vlx, "test_module_attr") is mock_module

    def test_add_module_skips_attribute_if_not_overwriting(self, vlx, mock_module):
        """
        Tests that if the attribute exists and overwrite_attributes=False,
        a warning is logged and the existing attribute is not replaced.
        """
        # 1. Pre-populate the attribute on VoluxOperator (using the existing core module)
        existing_module = next(iter(vlx.modules.values()))
        setattr(vlx, "test_module_attr", existing_module)
        
        # 2. Run test with the mock_module which claims the same attribute name
        with patch('logging.Logger.warning') as mock_log_warning:
            vlx.add_module(mock_module, overwrite_attributes=False)

            # Check warning logged
            mock_log_warning.assert_called_once()
            
            # Check that the attribute still points to the original module
            assert getattr(vlx, "test_module_attr") is existing_module

    def test_add_module_overwrites_attribute_if_allowed(self, vlx, mock_module):
        """
        Tests that if the attribute exists and overwrite_attributes=True,
        the attribute is replaced by the new module instance.
        """
        # 1. Pre-populate the attribute on VoluxOperator
        existing_module = next(iter(vlx.modules.values()))
        setattr(vlx, "test_module_attr", existing_module)
        
        # 2. Run test with the mock_module, allowing overwrite
        with patch('logging.Logger.warning') as mock_log_warning:
            module_uuid = vlx.add_module(mock_module, overwrite_attributes=True)

            # Check warning logged
            mock_log_warning.assert_called_once()
            
            # Check that the attribute now points to the new module
            assert getattr(vlx, "test_module_attr") is mock_module
            assert module_uuid == mock_module.UUID
