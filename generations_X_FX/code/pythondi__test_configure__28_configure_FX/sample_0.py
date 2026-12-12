from pytest import raises
from pythondi import (
    configure,
    configure_after_clear,
    Provider,
    InjectException,
    Container,
)

# Helper to ensure a clean state before and after tests
def setup_test_context():
    Container.clear()

def test_configure_success():
    """Tests successful configuration and validation of provider settings."""
    setup_test_context()
    
    provider = Provider()
    provider.bind(int, str)

    configure(provider=provider)

    # Assert that the provider is correctly stored in the container
    assert isinstance(Container.get(), Provider)
    assert Container.get().bindings[int] == str

    # Ensure the container state is reset after the test
    Container.clear()


def test_configure_double_injection_fails():
    """Tests that configuring a second provider raises InjectException."""
    setup_test_context()

    # 1. Initial successful injection
    provider1 = Provider()
    provider1.bind(str, int)
    configure(provider=provider1)
    
    # Verify initial state
    assert isinstance(Container.get(), Provider)

    # 2. Attempt second injection
    provider2 = Provider()
    provider2.bind(int, float)

    with raises(InjectException, match="Already injected"):
        configure(provider=provider2)

    # Ensure the container state remains unchanged after the failed attempt
    assert Container.get().bindings[str] == int
    
    # Ensure the container state is reset after the test
    Container.clear()

def test_configure_with_empty_provider():
    """Tests that configure works even if the provider has no bindings."""
    setup_test_context()
    
    provider = Provider() # Empty provider
    
    configure(provider=provider)
    
    # Assert that the provider is set, even if bindings are empty
    assert isinstance(Container.get(), Provider)
    assert len(Container.get().bindings) == 0
    
    Container.clear()
