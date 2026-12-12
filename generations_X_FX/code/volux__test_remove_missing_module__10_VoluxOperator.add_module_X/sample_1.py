import pytest
from unittest.mock import MagicMock, patch, call
import colorama

# Mock necessary classes and imports since we are writing isolated tests
# We assume the structure of the project requires these imports
class MockVoluxModule:
    def __init__(self, uuid, name, attr_name):
        self.UUID = uuid
        self._module_name = name
        self._module_attr = attr_name

    def validate_module(self):
        return True

    def _loaded(self):
        pass

# Mock VoluxBroker and VoluxOperator context
class MockVoluxBroker:
    def __init__(self, operator):
        pass

class VoluxOperator:
    def __init__(self):
        self.modules = {}
        self.permissions = {}
        self.broker = MockVoluxBroker(self)
        self.connections = {}
        self.threads = []
        self.running = False
        # Mock the attribute used by modules for testing
        self.module_ref = None

    # Helper method used in the function under test
    def validate_module(self, module):
        return module.validate_module()

    # The function under test (copied here for self-contained testing)
    def add_module(
        self,
        module,
        req_permissions=[],
        check_module_repeats=True,
        overwrite_attributes=False,
    ):
        import logging
        log = logging.getLogger()
        # Mock colorama usage for testing purposes
        Fore = colorama.Fore
        Style = colorama.Style

        if self.validate_module(
            module
        ):  # if the object passed is a valid module

            if check_module_repeats is True:

                loaded_module_types = [type(m) for m in self.modules.values()]
                if (
                    type(module) in loaded_module_types
                ):  # if this type of module is already in operator's modules

                    log.warning(
                        "{}a different instance of the module '{}' is already loaded{}".format(
                            Fore.YELLOW,
                            module._module_name,
                            Style.RESET_ALL,
                        )
                    )

            if module.UUID in self.modules.keys():

                raise Exception(
                    "this instance of module '{}' is already loaded! [{}{}{}]".format(
                        module._module_name,
                        Fore.GREEN,
                        module.UUID,
                        Style.RESET_ALL,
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
                        Fore.YELLOW,
                        module._module_name,
                        Style.RESET_ALL,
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
                        color=Fore.GREEN,
                        UUID=module.UUID,
                        reset=Style.RESET_ALL,
                    )
                )
                return module.UUID

        else:

            raise TypeError("module must be a subclass of VoluxModule")


# Fixtures and Setup
@pytest.fixture
def operator():
    # We need a fresh operator for each test
    op = VoluxOperator()
    return op

@pytest.fixture
def test_module():
    # Standard module setup
    return MockVoluxModule(
        uuid="test-uuid-123",
        name="TestModule",
        attr_name="module_ref"
    )

@pytest.fixture
def mock_logging():
    # Patch the logging system globally for these tests
    with patch('volux.operator.log') as mock_log:
        yield mock_log

class TestVoluxOperatorAddModule:

    # --- Success Cases ---

    def test_add_module_success(self, operator: VoluxOperator, test_module: MockVoluxModule, mock_logging):
        """Tests successful addition of a new module."""
        uuid = operator.add_module(test_module)

        # Assertions on internal state
        assert uuid == "test-uuid-123"
        assert test_module.UUID in operator.modules
        assert operator.modules[test_module.UUID] == test_module
        assert operator.permissions[test_module.UUID] == []
        assert getattr(operator, "module_ref") == test_module

        # Assertions on module state
        assert test_module.broker == operator.broker
        assert test_module.req_permissions == []

        # Assertions on logging
        mock_logging.info.assert_called_once()
        log_call = mock_logging.info.call_args[0][0]
        assert "module added: TestModule" in log_call

    def test_add_module_with_permissions(self, operator: VoluxOperator, test_module: MockVoluxModule, mock_logging):
        """Tests successful addition with custom required permissions."""
        permissions = ["read", "write"]
        uuid = operator.add_module(test_module, req_permissions=permissions)

        # Assertions on internal state
        assert uuid == "test-uuid-123"
        assert operator.permissions[test_module.UUID] == permissions
        assert test_module.req_permissions == permissions

        # Assertions on logging
        mock_logging.info.assert_called_once()

    # --- Failure/Error Cases ---

    def test_add_module_invalid_module_type(self, operator: VoluxOperator):
        """Tests failure when the provided object is not a subclass of VoluxModule."""
        # Mock an object that fails validate_module implicitly
        invalid_module = object()
        with pytest.raises(TypeError) as excinfo:
            operator.add_module(invalid_module)
        assert "module must be a subclass of VoluxModule" in str(excinfo.value)

    def test_add_module_uuid_collision(self, operator: VoluxOperator, test_module: MockVoluxModule):
        """Tests failure when a module with the same UUID is already loaded."""
        # Load the module once
        operator.add_module(test_module)

        # Create a new module instance with the same UUID
        collision_module = MockVoluxModule(
            uuid="test-uuid-123",
            name="CollisionModule",
            attr_name="other_ref"
        )

        with pytest.raises(Exception) as excinfo:
            operator.add_module(collision_module)

        assert "this instance of module 'CollisionModule' is already loaded!" in str(excinfo.value)

    # --- Logic/Behavior Cases ---

    def test_add_module_duplicate_type_check(self, operator: VoluxOperator, test_module: MockVoluxModule, mock_logging):
        """Tests warning emitted when the module type is already loaded, if check_module_repeats=True."""
        # 1. Load the module successfully
        operator.add_module(test_module)

        # 2. Create a new instance of the *same type*
        second_instance = MockVoluxModule(
            uuid="test-uuid-456",
            name="SecondInstance",
            attr_name="module_ref"
        )

        # 3. Add the second instance
        operator.add_module(second_instance)

        # Assert that the warning was logged
        mock_logging.warning.assert_called_once()
        log_call = mock_logging.warning.call_args[0][0]
        assert "a different instance of the module 'SecondInstance' is already loaded" in log_call

    def test_add_module_duplicate_type_suppressed(self, operator: VoluxOperator, test_module: MockVoluxModule, mock_logging):
        """Tests that type checking warning is suppressed when check_module_repeats=False."""
        operator.add_module(test_module)

        second_instance = MockVoluxModule(
            uuid="test-uuid-456",
            name="SecondInstance",
            attr_name="module_ref"
        )

        operator.add_module(second_instance, check_module_repeats=False)

        # Assert that no warning was logged regarding type repetition
        mock_logging.warning.assert_not_called()

    def test_add_module_attribute_not_present(self, operator: VoluxOperator, test_module: MockVoluxModule):
        """Tests that the module is correctly attached to operator if the attribute doesn't exist."""
        # Ensure the operator does not have the attribute initially
        if hasattr(operator, "module_ref"):
            delattr(operator, "module_ref")

        operator.add_module(test_module)

        # Assert the attribute was set
        assert getattr(operator, "module_ref") == test_module

    def test_add_module_attribute_present_warning_skipped(self, operator: VoluxOperator, test_module: MockVoluxModule, mock_logging):
        """Tests that if attribute is present and overwrite_attributes=False, a warning is logged and skipping occurs."""
        # 1. Pre-load a module into the attribute
        original_module = MockVoluxModule(uuid="old-uuid", name="Original", attr_name="module_ref")
        setattr(operator, "module_ref", original_module)

        # 2. Try adding the new module, but prevent overwrite
        operator.add_module(test_module, overwrite_attributes=False)

        # Assert the warning was logged
        mock_logging.warning.assert_called_once()
        log_call = mock_logging.warning.call_args[0][0]
        assert "Warning: attribute 'TestModule' is already being used by operator" in log_call
        assert "skipping..." in log_call

        # Assert the original module is still attached (i.e., no overwrite happened)
        assert getattr(operator, "module_ref") == original_module

    def test_add_module_attribute_present_overwrite(self, operator: VoluxOperator, test_module: MockVoluxModule, mock_logging):
        """Tests that if attribute is present and overwrite_attributes=True, it is overwritten."""
        # 1. Pre-load a module into the attribute
        original_module = MockVoluxModule(uuid="old-uuid", name="Original", attr_name="module_ref")
        setattr(operator, "module_ref", original_module)

        # 2. Try adding the new module, allowing overwrite
        operator.add_module(test_module, overwrite_attributes=True)

        # Assert the warning was logged
        mock_logging.warning.assert_called_once()
        log_call = mock_logging.warning.call_args[0][0]
        assert "Warning: attribute 'TestModule' is already being used by operator" in log_call
        assert "overwriting..." in log_call

        # Assert the new module is attached
        assert getattr(operator, "module_ref") == test_module
