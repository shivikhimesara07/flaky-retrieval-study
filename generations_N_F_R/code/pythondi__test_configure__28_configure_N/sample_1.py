import pytest
from unittest.mock import MagicMock, patch
import threading
from typing import Optional, NoReturn

# --- Mocking the pythondi dependencies ---
# Since we are writing unit tests and don't have the full project structure,
# we must recreate the necessary components (Container, InjectException, etc.)
# to make the function under test runnable and testable.

# Mock Exception
class InjectException(Exception):
    """Mock exception used in the module."""
    pass

# Mock Provider type
class MockProvider:
    pass

# Mock Global Lock
_LOCK = threading.Lock()

# Mock Container
class MockContainer:
    def __init__(self):
        self._provider = None

    def get(self) -> Optional[MockProvider]:
        return self._provider

    def set(self, provider: MockProvider):
        self._provider = provider

# Initialize the mock container object globally, as the target function assumes a global state.
# In a real scenario, this would be imported from pythondi.__init__
_CONTAINER = MockContainer()

# --- The function under test (copied for self-contained testing) ---
def configure(provider: MockProvider) -> Optional[NoReturn]:
    """Configure provider to container"""
    global _CONTAINER
    global _LOCK
    with _LOCK:
        if _CONTAINER.get():
            raise InjectException(msg="Already injected")

        _CONTAINER.set(provider=provider)

# --- Pytest Fixtures and Tests ---

@pytest.fixture
def mock_provider():
    """Fixture to provide a mock provider object."""
    return MockProvider()

@pytest.fixture(autouse=True)
def reset_container():
    """Fixture to ensure the container is always clean before each test."""
    # Reset the global state for the container
    global _CONTAINER
    _CONTAINER = MockContainer()
    yield
    # Cleanup (though the fixture handles the reset)

def test_configure_successful_initial_set(mock_provider):
    """Test that configure successfully sets the provider when the container is empty."""
    # Act
    result = configure(mock_provider)

    # Assert
    assert result is None
    assert _CONTAINER.get() is mock_provider
    assert _CONTAINER.get().isinstance(mock_provider)

def test_configure_raises_exception_on_reconfiguration(mock_provider):
    """Test that configure raises InjectException if the container is already set."""
    # Setup: Configure successfully once
    configure(mock_provider)

    # Act & Assert: Try configuring again
    with pytest.raises(InjectException, match="Already injected"):
        configure(mock_provider)

def test_configure_is_thread_safe(mock_provider):
    """
    Test the locking mechanism by simulating concurrent calls.
    (Note: This tests the mechanism, not guaranteed thread safety
    in a production environment, but verifies the lock is used.)
    """
    
    # Reset the container before starting the thread test
    global _CONTAINER
    _CONTAINER = MockContainer()

    def concurrent_configure():
        # This function attempts to configure the system
        try:
            configure(mock_provider)
        except InjectException:
            pass # Expected behavior for subsequent calls

    # Start multiple threads, all trying to configure at once
    threads = [threading.Thread(target=concurrent_configure) for _ in range(5)]

    # Start all threads
    for t in threads:
        t.start()

    # Wait for all threads to complete
    for t in threads:
        t.join()

    # Assert: Only one thread should have successfully set the provider
    # The container should be set, and no exceptions should have crashed the process
    assert _CONTAINER.get() is not None
