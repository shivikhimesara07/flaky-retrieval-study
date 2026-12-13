import pytest
from pythondi import (
    configure,
    Provider,
    Container,
    InjectException,
    # Assuming _LOCK is available or mocked if needed, 
    # but for basic testing, we rely on the atomic nature of the function call.
)

def test_configure_success():
    """
    Tests that configure successfully sets the provider into the container
    when the container is initially empty.
    """
    # Ensure clean state
    Container.clear()
    
    # Setup
    test_provider = Provider()
    
    # Execution
    configure(provider=test_provider)
    
    # Assertion
    configured_provider = Container.get()
    assert configured_provider is not None
    assert configured_provider is test_provider
    
    # Test persistence (optional, but good practice)
    assert Container.get() is configured_provider


def test_configure_failure_double_injection():
    """
    Tests that configuring a second time raises InjectException.
    """
    # 1. Initial successful configuration
    Container.clear()
    provider1 = Provider()
    configure(provider=provider1)
    
    # 2. Attempting a second configuration
    provider2 = Provider()
    
    # Assertion using pytest.raises
    with pytest.raises(InjectException) as excinfo:
        configure(provider=provider2)
    
    # Check the specific error message
    assert "Already injected" in str(excinfo.value)

def test_configure_state_integrity():
    """
    Tests that the state of the container is correctly managed during configuration.
    """
    Container.clear()
    
    # 1. Initial check
    assert Container.get() is None
    
    # 2. Configuration
    provider = Provider()
    configure(provider)
    
    # 3. Post-configuration check
    assert Container.get() == provider
    
    # 4. Check that the configuration remains stable (e.g., if we try to clear and reconfigure, 
    # the subsequent state is correct, though this tests the overall module interaction)
    Container.clear()
    assert Container.get() is None
