from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)
from typing import Any

def test_configure_successful_initialization():
    """
    Tests that configure successfully sets the provider when the container is empty.
    """
    Container.clear()
    
    # 1. Setup
    test_provider = Provider()
    
    # 2. Execution
    configure(provider=test_provider)
    
    # 3. Assertions
    configured_provider = Container.get()
    assert configured_provider is not None
    assert configured_provider is test_provider

def test_configure_raises_injectexception_if_already_configured():
    """
    Tests that configure raises InjectException if a provider is already set.
    """
    # 1. Setup (Initial successful configuration)
    Container.clear()
    initial_provider = Provider()
    configure(provider=initial_provider)

    # 2. Setup (Attempting to reconfigure with a different provider)
    new_provider = Provider()

    # 3. Execution & Assertion
    with raises(InjectException) as excinfo:
        configure(provider=new_provider)

    # Verify the specific error message
    assert "Already injected" in str(excinfo.value)

def test_configure_state_persistence():
    """
    Tests that the configured provider remains in place after multiple operations
    (ensuring configure doesn't accidentally reset the state).
    """
    # 1. Setup
    Container.clear()
    p1 = Provider()
    configure(provider=p1)
    
    # 2. Check initial state
    assert Container.get() is p1
    
    # 3. Simulate an operation that might implicitly re-run setup (e.g., a theoretical getter call)
    # We just verify that the state is stable
    p_current = Container.get()
    assert p_current is p1
