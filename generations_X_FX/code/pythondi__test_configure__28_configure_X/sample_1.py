from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)

def test_configure_success():
    """Tests that configure successfully sets the provider in the container."""
    # Setup
    provider = Provider()
    Container.clear()

    # Action
    configure(provider=provider)

    # Assert
    # Check that the container now holds the provider
    assert Container.get() is provider
    # Ensure the provider is correctly stored
    assert isinstance(Container.get(), Provider)


def test_configure_already_injected_raises_exception():
    """Tests that calling configure a second time raises InjectException."""
    # Setup
    provider1 = Provider()
    provider2 = Provider()
    Container.clear()

    # Action 1: Successful first injection
    configure(provider=provider1)

    # Action 2: Attempting a second injection
    with raises(InjectException) as excinfo:
        configure(provider=provider2)

    # Assert
    # Check the specific error message
    assert "Already injected" in str(excinfo.value)
    
    # Ensure the container still holds the original provider (provider1)
    assert Container.get() is provider1
