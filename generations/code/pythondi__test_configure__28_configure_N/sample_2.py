import pytest
from typing import Optional, NoReturn
from unittest.mock import MagicMock, patch
import threading

# --- Mocking the environment of pythondi ---
# We must define the necessary classes and global state used by configure
class InjectException(Exception):
    pass

class Provider:
    """A placeholder class for the provider type hint."""
    pass

# Global state mocks
_LOCK = threading.Lock()
class MockContainer:
    """A mock representation of the Container singleton."""
    def __init__(self):
        self._provider = None

    def get(self):
        return self._provider

    def set(self, provider: Provider):
        self._provider = provider

# We will patch the actual imports later, but define them here for context.
Container = MockContainer()

# The function under test (copied here for testing purposes, but in a real scenario, 
# we would mock the imports and test the function in place).
def configure(provider: Provider) -> Optional[NoReturn]:
    """Configure provider to container"""
    # We use the mocked global lock and container
    global _LOCK
    global Container
    
    with _LOCK:
        if Container.get():
            raise InjectException(msg="Already injected")

        Container.set(provider=provider)

# --------------------------------------------

@pytest.fixture
def mock_provider() -> Provider:
    """Fixture to provide a consistent mock provider."""
    return Provider()

# We use patch.object to ensure that the global state changes within the test 
# are clean and isolated, although in this specific case, we are testing the function
# defined *with* the mocks, so simple setup/teardown might suffice.

def test_configure_successful_injection(mock_provider):
    """
    Test case where the container is empty, and the provider is successfully set.
    """
    # Reset state before test
    Container._provider = None
    
    # Execute the function
    configure(mock_provider)

    # Assertions
    # 1. Check if the state was set
    assert Container.get() is mock_provider
    
    # 2. Check that no exception was raised (implicitly handled by test success)


def test_configure_already_injected_raises_exception(mock_provider):
    """
    Test case where the container already holds a value, leading to an injection failure.
    """
    # Setup: Pre-inject a provider
    Container.set(mock_provider)
    
    # New provider attempt
    new_provider = Provider()
    
    # Assert that calling configure raises InjectException
    with pytest.raises(InjectException) as excinfo:
        configure(new_provider)

    # Assert the specific error message
    assert "Already injected" in str(excinfo.value)


# Note on locking: Testing the lock mechanism in isolation requires multi-threading 
# and complex setup (e.g., starting multiple threads simultaneously), which is 
# usually outside the scope of a basic unit test unless the lock logic itself 
# is the primary subject. The current tests verify the state transitions (empty -> set, 
# set -> fail) which is the core business logic protected by the lock.
