import pytest
from unittest.mock import MagicMock, patch
from uuid import uuid4

# Assuming these imports exist in the actual project structure
# We define minimal mocks to ensure the tests run independently.
class MockVoluxBroker:
    pass

class MockVoluxModule:
    """Minimal mock for the base module class."""
    UUID = uuid4()
    _module_name = "TestModule"
    _module_attr = "test_module_attr"

    def __init__(self):
        self.broker = None
        self.req_permissions = []

    def _loaded(self):
        pass

    def __eq__(self, other):
        return self.UUID == other.UUID

class VoluxOperator:
    """Minimal mock of VoluxOperator for testing."""
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker()
        self.connections = {}
        self.threads = []
        self.running = False
        # Initialize module attribute for testing overwrite logic
        self.test_module_attr = None

    # The method under test
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        # Mocking validate_module for testing purposes
        def validate_module(m):
            return isinstance(m, MockVoluxModule)

        self.validate_module = validate_module

        if self.validate_module(module):

            if check_module_repeats is True:

                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):

                    # Mocking log and colorama for testing
                    from unittest.mock import MagicMock
                    log = MagicMock()
                    colorama = MagicMock()
                    log.warning(
                        "{}a different instance of the module '{}' is already loaded{}".format(
                            colorama.Fore.YELLOW,
                            module._module_name,
                            colorama.Style.RESET_ALL,
                        )
                    )

            if module.UUID in self.modules.keys():

                # Mocking log and colorama for testing
                from unittest.mock import MagicMock
                colorama = MagicMock()
                raise Exception(
                    "this instance of module '{}' is already loaded! [{}{}{}]".format(
                        module._module_name,
                        colorama.Fore.GREEN,
                        module.UUID,
                        colorama.Style.RESET_ALL,
                    )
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

                if module._module_attr in dir(self):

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

                module._loaded()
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


# --- Pytest Setup ---

# Use patch decorators to mock external dependencies like log and colorama
# Since the code uses `log.warning` and `colorama.Fore`, we need to mock these.
@patch("volux.operator.log")
@patch("volux.operator.colorama")
class TestVoluxOperatorAddModule:

    def setup_method(self, method):
        # Reinitialize the operator before each test
        self.vlx = VoluxOperator()
        # Reset mocks
        self.mock_log = self.args[0]
        self.mock_colorama = self.args[1]

    # --- Test Case 1: Successful Addition (Happy Path) ---
    def test_add_module_success(self, mock_colorama, mock_log):
        module1 = MockVoluxModule()
        module1.UUID = uuid4()
        module1._module_attr = "unique_attr_1"
        module1.req_permissions = ["read"]
        
        # Mock the dir() check to ensure the attribute doesn't exist initially
        with patch.object(self.vlx, 'dir', return_value=['modules', 'permissions', 'broker']):
            
            result_uuid = self.vlx.add_module(module1, req_permissions=["read"])

        # Assertions
        assert result_uuid == module1.UUID
        assert module1.UUID in self.vlx.modules
        assert self.vlx.permissions[module1.UUID] == ["read"]
        assert hasattr(self.vlx, "unique_attr_1") and self.vlx.unique_attr_1 == module1
        
        # Assert lifecycle methods were called
        module1._loaded.assert_called_once()
        
        # Assert logging
        mock_log.info.assert_called_once()

    # --- Test Case 2: Validation Failure (Wrong Type) ---
    def test_add_module_invalid_module_type(self, mock_colorama, mock_log):
        # Use a simple object that is not a MockVoluxModule
        invalid_module = MagicMock()
        
        with pytest.raises(TypeError) as excinfo:
            self.vlx.add_module(invalid_module)
        
        assert "module must be a subclass of VoluxModule" in str(excinfo.value)
        mock_log.info.assert_not_called()

    # --- Test Case 3: UUID Collision ---
    def test_add_module_uuid_collision(self, mock_colorama, mock_log):
        module1 = MockVoluxModule()
        module1.UUID = uuid4()
        
        # Add the module first
        self.vlx.add_module(module1)

        # Create a second module with the same UUID
        module2 = MockVoluxModule()
        module2.UUID = module1.UUID
        
        with pytest.raises(Exception) as excinfo:
            self.vlx.add_module(module2)
        
        assert "this instance of module" in str(excinfo.value)
        # Check if the original module is still present
        assert module1.UUID in self.vlx.modules

    # --- Test Case 4: Type Collision (Check Repeats = True) ---
    def test_add_module_type_collision_warning(self, mock_colorama, mock_log):
        module1 = MockVoluxModule()
        module1.UUID = uuid4()
        self.vlx.add_module(module1)

        # Create a second instance of the same type
        module2 = MockVoluxModule()
        module2.UUID = uuid4() # Must have a different UUID to succeed
        
        # The test checks that the warning is logged, but the module is still added
        self.vlx.add_module(module2)

        # Assertions
        assert module2.UUID in self.vlx.modules
        
        # Assert that the type warning was logged
        mock_log.warning.assert_called()
        args, _ = mock_log.warning.call_args
        assert "a different instance of the module 'TestModule' is already loaded" in args[0]

    # --- Test Case 5: Attribute Overwrite (No Overwrite allowed) ---
    def test_add_module_attribute_overwrite_skipped(self, mock_colorama, mock_log):
        module1 = MockVoluxModule()
        module1.UUID = uuid4()
        module1._module_attr = "test_module_attr"

        # Pre-populate the operator with the attribute
        self.vlx.test_module_attr = MagicMock()

        # Add the new module, preventing overwrite
        self.vlx.add_module(module1, overwrite_attributes=False)

        # Assertions
        # The attribute should still hold the original mock, not the new module
        assert self.vlx.test_module_attr is not module1
        
        # Assert warning and skipping
        mock_log.warning.assert_called_once()
        args, _ = mock_log.warning.call_args
        assert "skipping..." in args[0]
        
        # Ensure module still registered
        assert module1.UUID in self.vlx.modules


    # --- Test Case 6: Attribute Overwrite (Overwrite allowed) ---
    def test_add_module_attribute_overwrite_applied(self, mock_colorama, mock_log):
        module1 = MockVoluxModule()
        module1.UUID = uuid4()
        module1._module_attr = "test_module_attr"

        # Pre-populate the operator with the attribute
        self.vlx.test_module_attr = MagicMock()

        # Add the new module, allowing overwrite
        self.vlx.add_module(module1, overwrite_attributes=True)

        # Assertions
        # The attribute should now hold the new module
        assert self.vlx.test_module_attr is module1
        
        # Assert warning and overwriting
        mock_log.warning.assert_called_once()
        args, _ = mock_log.warning.call_args
        assert "overwriting..." in args[0]

    # --- Test Case 7: Module Setup Verification (Broker & Permissions) ---
    def test_add_module_sets_broker_and_permissions(self, mock_colorama, mock_log):
        module1 = MockVoluxModule()
        module1.UUID = uuid4()
        
        custom_perms = ["execute", "view"]
        
        self.vlx.add_module(module1, req_permissions=custom_perms)

        # Assertions
        # 1. Broker link
        assert module1.broker is self.vlx.broker
        
        # 2. Permissions attribute
        assert module1.req_permissions == custom_perms
        
        # 3. Operator permissions map
        assert self.vlx.permissions[module1.UUID] == custom_perms
