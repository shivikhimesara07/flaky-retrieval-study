import pytest
from unittest.mock import MagicMock, patch
import sys

# --- Setup Mock Classes (since we don't have the full codebase) ---

# Mock the dependencies needed for VoluxOperator to function
class MockVoluxModule:
    """Base class for modules."""
    def __init__(self, uuid_val, module_name, attr_name="module_instance"):
        self.UUID = uuid_val
        self._module_name = module_name
        self._module_attr = attr_name

    def _loaded(self):
        pass # Mock method

    @property
    def _module_name(self):
        return self._module_name

# Mock the broker dependency
class MockVoluxBroker:
    """Mock of VoluxBroker."""
    pass

# Mock VoluxOperator and its constructor behavior
class VoluxOperator:
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker()
        self.connections = {}
        self.threads = []
        self.running = False
        # This mock ensures the base class structure needed by the test
        self.cli_module_instance = None

    def validate_module(self, module):
        """Minimal implementation required for the test."""
        return isinstance(module, MockVoluxModule)

    # The function under test (copied from the prompt)
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # Implementation goes here (copied logic)
        import logging
        # Mock log and colorama usage for robustness
        log = logging
        colorama = MagicMock()

        if self.validate_module(
            module
        ):  # if the object passed is a valid module

            if check_module_repeats is True:

                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):  # if this type of module is already in operator's modules

                    # Mocking the log warning behavior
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
def operator():
    """Fixture to provide a fresh VoluxOperator instance."""
    return VoluxOperator()

@pytest.fixture
def new_module():
    """Fixture to provide a new, valid module instance."""
    return MockVoluxModule(uuid_val="test-uuid-1", module_name="TestModule")

# --- Tests ---

class TestVoluxOperatorAddModule:

    @patch('logging.warning')
    @patch('logging.info')
    def test_successful_addition(self, mock_log_info, mock_log_warning, operator, new_module):
        """Tests the basic successful addition of a module."""
        
        # Action
        uuid = operator.add_module(new_module)
        
        # Assertions
        assert uuid == "test-uuid-1"
        assert new_module.UUID in operator.modules
        assert operator.modules[new_module.UUID] is new_module
        assert new_module.req_permissions == []
        mock_log_info.assert_called()
        mock_log_warning.assert_not_called()

    def test_addition_with_permissions(self, operator, new_module):
        """Tests that required permissions are correctly set on the module."""
        permissions = ["READ", "WRITE"]
        
        # Action
        operator.add_module(new_module, req_permissions=permissions)
        
        # Assertion
        assert new_module.req_permissions == permissions

    def test_raises_typeerror_for_invalid_module(self, operator):
        """Tests that a non-module object raises TypeError."""
        invalid_module = MagicMock()
        
        with pytest.raises(TypeError, match="module must be a subclass of VoluxModule"):
            operator.add_module(invalid_module)

    def test_raises_exception_on_instance_duplicate(self, operator, new_module):
        """Tests that adding an existing instance (by UUID) raises an Exception."""
        # Setup: Load the module once
        operator.add_module(new_module)
        
        # Create a second module with the exact same UUID
        duplicate_module = MockVoluxModule(uuid_val="test-uuid-1", module_name="DuplicateModule")

        # Action & Assertion
        with pytest.raises(Exception, match="this instance of module 'DuplicateModule' is already loaded!"):
            operator.add_module(duplicate_module)

    @patch('logging.warning')
    def test_warning_on_type_duplicate_if_check_enabled(self, mock_log_warning, operator):
        """Tests warning when a module of the same class type is added again."""
        
        # Setup: Load the first instance
        mod1 = MockVoluxModule(uuid_val="A", module_name="TypeA")
        operator.add_module(mod1)
        
        # Create a second instance of the same type
        mod2 = MockVoluxModule(uuid_val="B", module_name="TypeB")

        # Action
        operator.add_module(mod2)

        # Assertion: Check if the warning log was called
        mock_log_warning.assert_called()
        # Check that the second instance (mod2) was still added successfully (UUID is unique)
        assert mod2.UUID in operator.modules
        assert len(operator.modules) == 2

    @patch('logging.warning')
    def test_type_duplicate_is_suppressed_if_check_disabled(self, mock_log_warning, operator):
        """Tests that the type warning is skipped if check_module_repeats=False."""
        
        # Setup: Load the first instance
        mod1 = MockVoluxModule(uuid_val="A", module_name="TypeA")
        operator.add_module(mod1)
        
        # Create a second instance of the same type
        mod2 = MockVoluxModule(uuid_val="B", module_name="TypeB")

        # Action
        operator.add_module(mod2, check_module_repeats=False)

        # Assertion: Check that the warning log was NOT called
        mock_log_warning.assert_not_called()
        # Check that the second instance (mod2) was still added successfully
        assert mod2.UUID in operator.modules
        assert len(operator.modules) == 2

    def test_attribute_overwrite_success(self, operator):
        """Tests successful addition when the module attribute is overwritten."""
        
        # Setup: Manually set the operator attribute to simulate existing usage
        operator.cli_module_instance = MockVoluxModule(uuid_val="OLD", module_name="OldModule")
        
        # Create the new module
        new_module = MockVoluxModule(uuid_val="NEW", module_name="NewModule", attr_name="cli_module_instance")
        
        # Action
        # We need to patch logging here to check the warning type
        with patch('logging.warning') as mock_log:
            new_module_uuid = operator.add_module(
                new_module,
                overwrite_attributes=True
            )

        # Assertions
        assert new_module_uuid == "NEW"
        # Check that the operator's attribute now points to the new module
        assert getattr(operator, "cli_module_instance") is new_module
        mock_log.assert_called_with("Warning: attribute 'NewModule' is already being used by operator, overwriting...")


    @patch('logging.warning')
    def test_attribute_warning_when_overwrite_disabled(self, mock_log_warning, operator):
        """Tests warning when the module attribute exists but overwrite is False."""

        # Setup: Manually set the operator attribute to simulate existing usage
        operator.cli_module_instance = MockVoluxModule(uuid_val="OLD", module_name="OldModule")

        # Create the new module
        new_module = MockVoluxModule(uuid_val="NEW", module_name="NewModule", attr_name="cli_module_instance")

        # Action
        # We need to patch logging here to check the warning type
        operator.add_module(
            new_module,
            overwrite_attributes=False
        )

        # Assertions
        # The module was NOT added to the operator's attribute
        assert getattr(operator, "cli_module_instance") is not new_module
        # Check that the warning log was called
        mock_log_warning.assert_called()
        # Check the content of the warning (optional but good practice)
        warning_call = mock_log_warning.call_args[0][0]
        assert "Warning: attribute 'NewModule' is already being used by operator" in warning_call
