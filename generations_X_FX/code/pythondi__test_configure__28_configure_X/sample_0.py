from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)

# Test Case 1: Successful initial configuration
def test_configure_successfully_sets_provider():
    """Tests that configure correctly registers the provider when the container is empty."""
    Container.clear()
    provider = Provider()
    provider.bind(int, str)

    configure(provider=provider)

    # Assert that the container now holds the provider
    assert Container.get() is not None
    assert isinstance(Container.get(), Provider)
    # Assert that the bindings were preserved
    assert Container.get().bindings.get(int) == str

# Test Case 2: Failure when configuration is attempted twice
def test_configure_raises_exception_if_already_configured():
    """Tests that configure raises InjectException if the container already has a provider."""
    Container.clear()
    provider1 = Provider()
    configure(provider=provider1)

    # Ensure the configuration worked the first time
    assert Container.get() is provider1

    # Attempt to configure again with a different provider
    provider2 = Provider()
    with raises(InjectException, match="Already injected"):
        configure(provider=provider2)

    # Ensure the original provider remains in place and the container state is unchanged
    assert Container.get() is provider1

# Test Case 3: Verifying provider registration without bindings
def test_configure_registers_provider_even_without_bindings():
    """Tests that configure works even if the provider hasn't been bound yet."""
    Container.clear()
    provider = Provider()

    configure(provider=provider)

    assert Container.get() is provider
    # Check that bindings dictionary exists but is empty
    assert isinstance(Container.get().bindings, dict)
    assert not Container.get().bindings

# Test Case 4: Isolation check (ensure subsequent tests start clean)
def test_configure_isolation():
    """Ensures that configuration from one test doesn't interfere with another."""
    
    # Setup a temporary, isolated context
    Container.clear()
    
    # First configuration attempt (should succeed)
    p1 = Provider()
    p1.bind(str, float)
    configure(provider=p1)
    assert Container.get() is p1
    
    # Clear state for the next logical test flow
    Container.clear()

    # Second configuration attempt (should succeed in the new clean container)
    p2 = Provider()
    p2.bind(int, bool)
    configure(provider=p2)
    assert Container.get() is p2
    assert Container.get().bindings.get(int) == bool
