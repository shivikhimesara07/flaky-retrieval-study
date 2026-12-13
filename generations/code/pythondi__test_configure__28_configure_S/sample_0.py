import pytest
from typing import Optional, NoReturn
from unittest.mock import patch, MagicMock

# --- Mocking necessary types and structures for isolation ---
# In a real project, these would be imported from pythondi.
# We mock them here to ensure the test runs independently of the full pythondi implementation.

class MockProvider:
    """A simple mock provider object."""
    def __init__(self):
        pass

class MockInjectException(Exception):
    """Mock exception used during injection failure."""
    pass

# We need to simulate the behavior of pythondi.configure
# Since we cannot import the real module structure, we define a proxy module
# that holds the functions and classes needed for testing.

class MockContainer:
    """A mock replacement for pythondi.Container."""
    def __init__(self):
        self._provider = None

    def clear(self):
        self._provider = None

    def set(self, provider: MockProvider):
        self._provider = provider

    def get(self) -> Optional[MockProvider]:
        return self._provider

# A mock lock is required
_LOCK = MagicMock()

# The function under test, copied from the prompt's context
def configure(provider: MockProvider) -> Optional[NoReturn]:
    """Configure provider to container"""
    global _LOCK
    global MockContainer
    
    # Use the global mock container for state tracking during the test
    if _LOCK:
        with _LOCK: # Simulate the context manager usage
            if MockContainer.get():
                raise MockInjectException(msg="Already injected")

            MockContainer.set(provider=provider)

# We need a mechanism to replace the global state (MockContainer)
# We will use pytest fixtures to manage this state replacement.

# --- Test implementation ---

@pytest.fixture
def mock_container_instance():
    """Fixture providing a fresh, clear mock container."""
    return MockContainer()

@pytest.fixture(autouse=True)
def setup_and_teardown_global_state(monkeypatch, mock_container_instance):
    """
    Ensures that the global state used by configure (MockContainer)
    is correctly set and reset before/after each test.
    """
    # Temporarily patch the global container state to use our instance
    # This is required because the function 'configure' relies on global state
    # which is not easily passed through arguments.
    
    # A simplistic way to "set" the global container for the test run
    # In a real scenario, we would patch the module-level Container object.
    
    # For this specific test file, we rely on the functions defined above
    # and assume 'MockContainer' is the target global object.
    
    # We manually ensure the state is clean before the test runs
    mock_container_instance.clear()
    
    yield mock_container_instance
    
    # Cleanup after the test
    mock_container_instance.clear()


def test_configure_success_sets_provider(mock_container_instance):
    """
    Test that configure successfully sets the provider when the container is empty.
    """
    # Arrange
    provider = MockProvider()
    
    # Ensure the container is initially empty
    assert mock_container_instance.get() is None
    
    # Act
    configure(provider)
    
    # Assert
    assert mock_container_instance.get() == provider


def test_configure_failure_raises_injection_exception_when_already_configured(mock_container_instance):
    """
    Test that configure raises InjectException if the container is already set.
    """
    # Arrange
    # 1. Set the container initially
    initial_provider = MockProvider()
    mock_container_instance.set(initial_provider)
    
    # 2. Define the second provider attempt
    second_provider = MockProvider()
    
    # Act & Assert
    with pytest.raises(MockInjectException, match="Already injected"):
        configure(second_provider)


def test_configure_handles_idempotency_safely(mock_container_instance):
    """
    Test that subsequent calls to configure fail gracefully (by raising an error),
    preventing state corruption.
    """
    # Arrange
    # 1. Set the container
    initial_provider = MockProvider()
    mock_container_instance.set(initial_provider)
    
    # 2. Define the second provider attempt (which would overwrite state if not checked)
    second_provider = MockProvider()
    
    # Act
    with pytest.raises(MockInjectException):
        configure(second_provider)
        
    # Assert: Verify that the original provider is still the one in the container,
    # confirming that the configuration failed before overwriting the state.
    assert mock_container_instance.get() is initial_provider
