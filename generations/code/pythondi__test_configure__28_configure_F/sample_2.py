from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)

def test_configure_successful_initial_setup():
    """
    Tests that configure successfully sets the container and the provider's state.
    """
    # Arrange
    provider = Provider()
    # Simulate binding a dependency
    provider.bind(str, "test_string")

    # Act
    configure(provider=provider)

    # Assert
    assert isinstance(Container.get(), Provider)
    configured_provider = Container.get()
    # Check if the binding was registered correctly
    assert configured_provider.bindings['test_string'] == "test_string"


def test_configure_raises_on_duplicate_injection():
    """
    Tests that calling configure a second time raises InjectException.
    """
    # Arrange
    # First successful configuration
    provider1 = Provider()
    configure(provider=provider1)

    # Act & Assert
    # Attempting to configure again should fail
    with raises(InjectException) as excinfo:
        provider2 = Provider()
        configure(provider=provider2)
    
    assert "Already injected" in str(excinfo.value)


def test_configure_handles_empty_provider_successfully():
    """
    Tests that configure works even if the provided Provider has no bindings.
    """
    # Arrange
    provider = Provider() # Empty provider
    
    # Act
    configure(provider=provider)
    
    # Assert
    assert isinstance(Container.get(), Provider)
    # We assert that the container is set, even if it's empty
    assert len(Container.get().bindings) == 0
