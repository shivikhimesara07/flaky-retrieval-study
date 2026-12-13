from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)
from typing import Any

# Mocking a minimal provider for testing purposes if the actual Provider definition is complex
class MockProvider(Provider):
    pass

def test_configure_initial_setup_success():
    """
    Test that configure successfully sets up the Container when it is empty.
    """
    # 1. Setup
    provider = MockProvider()
    provider.bind(int, str)
    
    # Ensure container is initially empty
    assert Container.get() is None

    # 2. Execution
    configure(provider=provider)

    # 3. Assertions
    configured_provider = Container.get()
    assert configured_provider is not None
    assert isinstance(configured_provider, MockProvider)
    assert configured_provider.bindings[int] == str

def test_configure_re_call_raises_injectexception():
    """
    Test that calling configure a second time raises InjectException 
    because the container is already set.
    """
    # 1. Setup: First successful configuration
    provider1 = MockProvider()
    configure(provider=provider1)

    # 2. Execution & Assertion: Second configuration attempt fails
    provider2 = MockProvider()
    with raises(InjectException) as excinfo:
        configure(provider=provider2)
    
    assert "Already injected" in str(excinfo.value)

def test_configure_state_is_preserved_after_success():
    """
    Test that the state set by the first call is maintained before failure.
    """
    # 1. Setup: First successful configuration
    provider1 = MockProvider()
    provider1.bind(bool, int)
    configure(provider=provider1)

    # Check state
    assert Container.get().bindings[bool] == int
    
    # 2. Execution & Assertion: Second attempt fails (as expected)
    with raises(InjectException):
        configure(MockProvider())
