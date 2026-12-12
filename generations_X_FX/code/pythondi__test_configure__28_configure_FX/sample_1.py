from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)

# We use a fixture or teardown to ensure Container state is clean before and after tests
# since Container is a global state.

def test_configure_successful_initialization():
    """Tests that configure successfully registers a provider when the container is empty."""
    # Ensure clean state
    Container.clear()

    provider = Provider()
    provider.bind(int, str)

    # 1. Configure successfully
    configure(provider=provider)

    # 2. Assert state is correctly set
    assert isinstance(Container.get(), Provider)
    assert Container.get().bindings[int] == str

    # Ensure cleanup
    Container.clear()


def test_configure_prevents_double_injection():
    """Tests that configure raises InjectException if the container is already configured."""
    # Ensure clean state
    Container.clear()

    # --- First configuration (Success) ---
    provider1 = Provider()
    provider1.bind(int, str)
    configure(provider=provider1)
    assert Container.get() is not None

    # --- Second configuration (Failure) ---
    provider2 = Provider()
    provider2.bind(float, list)

    # Assert that attempting to configure again raises the specific exception
    with raises(InjectException, match="Already injected"):
        configure(provider=provider2)

    # Ensure cleanup
    Container.clear()
