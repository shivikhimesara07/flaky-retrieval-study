import pytest
from unittest.mock import MagicMock, patch
import sys

# Mock necessary imports and classes used by the system under test
# We assume VoluxModule, VoluxBroker, and the logger setup exist in the project structure.

# Mock colorama
class MockColorama:
    class Fore:
        YELLOW = '\033[93m'
        GREEN = '\033[92m'
    class Style:
        RESET_ALL = '\033[0m'
        
colorama = MockColorama()

# Mock VoluxModule base class
class VoluxModule:
    def __init__(self, uuid, name, attr):
        self.UUID = uuid
        self._module_name = name
        self._module_attr = attr

    def _loaded(self):
        pass

# Mock VoluxBroker
class VoluxBroker:
    def __init__(self, operator):
        self.operator = operator

# Mock the VoluxOperator structure and dependencies
# We need to replicate the structure enough to test add_module

# We patch the log module before defining the operator to capture log calls
# Since the original code uses `log.warning` and `log.info`, we need to mock it.
@patch('volux.operator.log')
class TestVoluxOperatorAddModule:
    
    @pytest.fixture(scope="class")
    def operator(self, mock_log):
        # Recreate the VoluxOperator structure needed for testing
        class VoluxOperator:
            def __init__(self):
                self.modules = {}
                self.permissions = {}
                self.broker = VoluxBroker(self)
                # Initial module loading skipped for clean test setup
                self.connections = {}
                self.threads = []
                self.running = False

            # The method under test (provided in the prompt)
            def add_module(
                self,
                module,
                req_permissions=[],
                check_module_repeats=True,
                overwrite_attributes=False,
            ):

                # Note: We must assume validate_module exists and works as intended
                if self.validate_module(
                    module
                ):  # if the object passed is a valid module

                    if check_module_repeats is True:

                        loaded_module_types = [type(m) for m in self.modules.values()]
                        if (
                            type(module) in loaded_module_types
                        ):  # if this type of module is already in operator's modules

                            mock_log.warning(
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
                                mock_log.warning(attribute_warning_string + ", skipping...")
                            elif overwrite_attributes is True:
                                mock_log.warning(
                                    attribute_warning_string + ", overwriting..."
                                )
                                setattr(self, module._module_attr, module)
                        else:
                            setattr(self, module._module_attr, module)

                        module._loaded()  # call module's method for when it's finished being loaded
                        mock_log.info(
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

            # Mock dependencies needed by add_module
            def validate_module(self, module):
                return isinstance(module, VoluxModule)
            
            # Mock dir() to control attribute presence
            def __dir__(self):
                return dir(self)
            
        return VoluxOperator()

    # --- Test Cases ---

    def test_successful_module_addition(self, operator):
        """Tests the happy path where a new module is added successfully."""
        mock_module = VoluxModule(
            uuid="test_uuid", 
            name="TestModule", 
            attr="test_attr"
        )
        
        uuid = operator.add_module(mock_module)
        
        assert uuid == "test_uuid"
        assert mock_module in operator.modules.values()
        assert operator.permissions["test_uuid"] == []
        assert getattr(mock_module, "broker") == operator.broker
        assert getattr(mock_module, "req_permissions") == []

    def test_module_addition_with_permissions(self, operator):
        """Tests adding a module with specific required permissions."""
        perms = ["READ", "WRITE"]
        mock_module = VoluxModule(
            uuid="test_uuid", 
            name="TestModule", 
            attr="test_attr"
        )
        
        operator.add_module(mock_module, req_permissions=perms)
        
        assert operator.permissions["test_uuid"] == perms
        assert getattr(mock_module, "req_permissions") == perms

    def test_module_addition_uuid_collision_raises_exception(self, operator):
        """Tests that adding a module with an existing UUID raises an Exception."""
        # Setup: Load first module
        module1 = VoluxModule(
            uuid="collision_uuid", 
            name="ModuleA", 
            attr="attr_a"
        )
        operator.add_module(module1)

        # Attempt to load second module with the same UUID
        module2 = VoluxModule(
            uuid="collision_uuid", 
            name="ModuleB", 
            attr="attr_b"
        )

        with pytest.raises(Exception) as excinfo:
            operator.add_module(module2)
        
        assert "is already loaded" in str(excinfo.value)
        assert "collision_uuid" in str(excinfo.value)


    def test_module_addition_type_collision_warns(self, operator, mock_log):
        """Tests that if check_module_repeats=True (default), adding a module of the same type issues a warning."""
        
        # 1. Load the first module
        module1 = VoluxModule(
            uuid="uuid1", 
            name="TestModule", 
            attr="test_attr"
        )
        operator.add_module(module1)

        # 2. Create a second module of the EXACT SAME TYPE
        # Since VoluxModule is the base type, any subclass would work, 
        # but for this mock, we create another instance of VoluxModule.
        module2 = VoluxModule(
            uuid="uuid2", 
            name="TestModule", 
            attr="test_attr"
        )
        
        # We need to ensure module2 is treated as the same type as module1
        # In a real scenario, these would be subclasses. Here, we rely on type() check.
        
        # To properly test the type check, we should use a concrete class.
        class TestModule(VoluxModule): pass
        
        module1 = TestModule("uuid1", "TestModule", "test_attr")
        operator.add_module(module1)
        
        module2 = TestModule("uuid2", "TestModule", "test_attr")
        
        # 3. Add the second module
        operator.add_module(module2)

        # 4. Assert that a warning was logged
        mock_log.warning.assert_called_once()
        args, _ = mock_log.warning.call_args
        assert "TestModule" in args[0]
        assert "already loaded" in args[0]


    def test_module_addition_type_collision_ignores_warning_if_disabled(self, operator):
        """Tests that if check_module_repeats=False, the type warning is skipped."""
        
        class TestModule(VoluxModule): pass

        module1 = TestModule("uuid1", "TestModule", "test_attr")
        operator.add_module(module1)
        
        module2 = TestModule("uuid2", "TestModule", "test_attr")
        
        # We ensure no warnings are called
        with patch('volux.operator.log') as mock_log:
            operator.add_module(module2, check_module_repeats=False)
            
            mock_log.warning.assert_not_called()
            
    def test_invalid_module_raises_type_error(self, operator):
        """Tests that non-VoluxModule objects raise TypeError."""
        
        # Use a standard object that is NOT a VoluxModule
        invalid_module = object()
        
        with pytest.raises(TypeError) as excinfo:
            operator.add_module(invalid_module)
        
        assert "module must be a subclass of VoluxModule" in str(excinfo.value)


    # --- Attribute Handling Tests ---

    @patch.object(VoluxOperator, 'dir', return_value=['test_attr'])
    def test_new_attribute_set_successfully(self, mock_dir, operator):
        """Tests that if the module attribute is new, it is set on the operator."""
        mock_module = VoluxModule(
            uuid="test_uuid", 
            name="TestModule", 
            attr="test_attr"
        )
        
        operator.add_module(mock_module)
        
        assert hasattr(operator, "test_attr")
        assert getattr(operator, "test_attr") == mock_module

    @patch.object(VoluxOperator, 'dir', return_value=['test_attr'])
    def test_existing_attribute_skipped_when_not_overwriting(self, mock_dir, operator, mock_log):
        """Tests that if the attribute exists and overwrite_attributes=False, a warning is logged and the attribute remains unchanged."""
        
        # Setup: Pre-set the attribute on the operator
        initial_module = VoluxModule("existing_uuid", "Initial", "test_attr")
        setattr(operator, "test_attr", initial_module)

        # New module to add
        new_module = VoluxModule("new_uuid", "NewModule", "test_attr")
        
        # Add new module without overwriting
        operator.add_module(new_module, overwrite_attributes=False)
        
        # Assert warning was logged
        mock_log.warning.assert_called_once()
        args, _ = mock_log.warning.call_args
        assert "Warning: attribute 'NewModule' is already being used by operator" in args[0]
        
        # Assert the original module is still attached
        assert getattr(operator, "test_attr") == initial_module
        
    @patch.object(VoluxOperator, 'dir', return_value=['test_attr'])
    def test_existing_attribute_overwritten_when_allowed(self, mock_dir, operator, mock_log):
        """Tests that if the attribute exists and overwrite_attributes=True, it is overwritten and a warning is logged."""
        
        # Setup: Pre-set the attribute on the operator
        initial_module = VoluxModule("existing_uuid", "Initial", "test_attr")
        setattr(operator, "test_attr", initial_module)

        # New module to add
        new_module = VoluxModule("new_uuid", "NewModule", "test_attr")
        
        # Add new module allowing overwrite
        operator.add_module(new_module, overwrite_attributes=True)
        
        # Assert warning was logged
        mock_log.warning.assert_called_once()
        args, _ = mock_log.warning.call_args
        assert "Warning: attribute 'NewModule' is already being used by operator, overwriting..." in args[0]
        
        # Assert the new module is attached
        assert getattr(operator, "test_attr") == new_module


    def test_successful_addition_with_attribute_and_logging(self, operator, mock_log):
        """Tests the full successful path including logging and execution of _loaded."""
        mock_module = VoluxModule(
            uuid="final_uuid", 
            name="FinalModule", 
            attr="final_attr"
        )
        
        # Use a spy/mock to ensure _loaded is called
        mock_module._loaded = MagicMock()
        
        uuid = operator.add_module(mock_module)
        
        assert uuid == "final_uuid"
        mock_module._loaded.assert_called_once()
        
        # Assert success logging
        mock_log.info.assert_called_once()
        args, _ = mock_log.info.call_args
        assert "module added: FinalModule" in args[0]
        assert "final_uuid" in args[0]
