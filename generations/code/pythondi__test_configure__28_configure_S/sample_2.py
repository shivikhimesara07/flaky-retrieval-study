import pytest
from typing import Optional
from unittest.mock import patch, MagicMock

# Assuming pythondi is structured such that we can import the dependencies
# Note: In a real scenario, we might need to mock the internal components 
# like _LOCK and InjectException if they are not exposed, but based on the prompt, 
# we assume we can access the necessary components.
from pythondi import configure, Container, Provider, InjectException

# We need to mock the internal lock mechanism since it's crucial for the logic
# and we want deterministic tests without thread interference.
# We mock the entire module where _LOCK resides (which we assume is pythondi)
@pytest.fixture
def mock_lock():
    """Fixture to mock the internal lock mechanism."""
    # We assume _LOCK is a threading.Lock object.
    # We will patch it to always yield control immediately for deterministic testing.
    with patch('pythondi._LOCK') as mock:
        # Ensure the mock lock object exists and can be used
        mock_lock.acquire.return_value = None
        mock_lock.release.return_value = None
        yield mock_lock

def test_configure_success_initial_setup(mock_lock):
    """
    Test that configure successfully sets the provider when the container is empty.
    """
    # Arrange: Ensure container is clear before the test
    Container.clear()
    
    # Create a fresh provider instance
    test_provider = Provider()

    # Act
    # We must ensure the lock is acquired (though our mock handles the internal logic)
    with patch('pythondi._LOCK') as mock_lock_internal:
        # Manually simulate the lock acquisition state before calling configure
        mock_lock_internal.acquire.return_value = True 
        
        try:
            configure(test_provider)
        except Exception as e:
            pytest.fail(f"configure raised unexpected exception: {e}")
        
        # Assert 1: The provider was set in the container
        assert Container.get() == test_provider
        
        # Assert 2: The lock was acquired and released
        mock_lock_internal.acquire.assert_called_once()
        mock_lock_internal.release.assert_called_once()

def test_configure_failure_already_configured(mock_lock):
    """
    Test that configure raises InjectException when the container already holds a provider.
    """
    # Arrange: Pre-configure the container
    initial_provider = Provider()
    Container.set(provider=initial_provider)
    
    # Create a new provider instance for the failed attempt
    new_provider = Provider()

    # Act & Assert: Check that calling configure raises InjectException
    with patch('pythondi._LOCK') as mock_lock_internal:
        # We simulate the lock being acquired
        mock_lock_internal.acquire.return_value = True
        
        with pytest.raises(InjectException) as excinfo:
            configure(new_provider)

        # Assert 1: The exception message is correct
        assert "Already injected" in str(excinfo.value)
        
        # Assert 2: The container state was not changed (it still holds the initial provider)
        assert Container.get() is initial_provider
        
        # Assert 3: The lock was acquired (but not released, as the function exits early)
        mock_lock_internal.acquire.assert_called_once()


def test_configure_idempotency_failure_with_different_providers(mock_lock):
    """
    Test that even if the new provider is different, the failure case is handled correctly.
    """
    # Arrange: Pre-configure the container
    initial_provider = Provider()
    Container.set(provider=initial_provider)
    
    # Create a new provider instance that is definitely not the original one
    new_provider = Provider()

    # Act & Assert: Check that calling configure raises InjectException
    with patch('pythondi._LOCK') as mock_lock_internal:
        mock_lock_internal.acquire.return_value = True
        
        with pytest.raises(InjectException):
            configure(new_provider)

        # Assert: The container still holds the initial provider
        assert Container.get() is initial_provider

def test_configure_consistency_when_container_is_not_empty(mock_lock):
    """
    Ensure that if the container has *some* state (even if not just a Provider),
    the 'Already injected' check works (assuming Container.get() checks the provider state).
    
    Note: This test relies on the internal implementation of Container.get() 
    which is defined to return None if not set, and the existing tests suggest 
    Container.get() is sufficient for the check.
    """
    # Arrange: Set a non-provider object to test the logic path
    non_provider_object = object()
    
    # Temporarily override Container.get() to return something non-None, 
    # simulating a non-empty state where the check passes the initial 'if Container.get()'
    with patch('pythondi.Container.get', return_value=non_provider_object):
        
        # Create a fresh provider instance
        new_provider = Provider()

        # Act & Assert: Check that calling configure raises InjectException
        with patch('pythondi._LOCK') as mock_lock_internal:
            mock_lock_internal.acquire.return_value = True
            
            with pytest.raises(InjectException):
                configure(new_provider)

            # Assert: The container state (as seen by the mock) was not changed
            # (We verify the mock call to Container.set was NOT made)
            # Since we cannot easily mock the entire internal logic flow, we rely on the exception.
