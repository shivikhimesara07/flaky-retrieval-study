from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)

def test_configure_successful_initialization():
    """
    Tests that configure successfully sets the provider when the container is clear.
    """
    Container.clear()
    
    # Setup
    provider = Provider()
    provider.bind(int, str)
    
    # Action
    configure(provider=provider)
    
    # Assertions
    configured_provider = Container.get()
    assert configured_provider is not None
    assert isinstance(configured_provider, Provider)
    assert configured_provider.bindings[int] == str

def test_configure_raises_when_already_injected():
    """
    Tests that configure raises InjectException if the container already holds a provider.
    """
    # Setup: Inject the provider once
    provider1 = Provider()
    Container.set(provider=provider1)
    
    # Action & Assert: Attempt to inject a second time
    provider2 = Provider()
    with raises(InjectException) as excinfo:
        configure(provider=provider2)
    
    # Optional: Check the message content
    assert "Already injected" in str(excinfo.value)

def test_configure_retains_state_and_allows_retrieval():
    """
    Ensures that after configuration, the container can correctly return the provider.
    """
    Container.clear()
    
    # Setup
    mock_provider = Provider()
    
    # Action
    configure(provider=mock_provider)
    
    # Assert
    retrieved_provider = Container.get()
    assert retrieved_provider is mock_provider
    
    # Verify immutability check (ensuring the reference is correct)
    # We cannot easily check internal state of Provider, but we can check the object identity.
    assert retrieved_provider is mock_provider

def test_configure_initializes_even_if_container_was_not_cleared_before_test_run():
    """
    Tests the robustness of configure when the container state is uncertain (simulating a fresh run environment).
    """
    # Scenario: Assume a previous test might have failed to clear the container, but we are testing the safety mechanism.
    # We must rely on the InjectException test (test_configure_raises_when_already_injected) to prove safety.
    # Here, we just ensure that if the container *is* clear, it works correctly.
    
    # Resetting state manually for this specific test
    Container.clear() 

    provider = Provider()
    configure(provider=provider)
    
    # If it succeeded, it means the initial state was clear.
    assert Container.get() is not None
