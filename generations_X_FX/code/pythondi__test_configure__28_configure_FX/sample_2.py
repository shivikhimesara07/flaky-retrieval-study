from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)

def test_configure_success():
    """Test successful configuration when the container is empty."""
    # Arrange
    provider = Provider()
    provider.bind(int, str)

    # Act
    configure(provider=provider)

    # Assert
    assert isinstance(Container.get(), Provider)
    assert Container.get().bindings[int] == str

    # Clean up state
    Container.clear()

def test_configure_already_configured_fails():
    """Test that configure raises InjectException if the container is already set."""
    # Arrange
    # First configuration sets the container
    provider1 = Provider()
    provider1.bind(float, int)
    configure(provider=provider1)

    # Act & Assert
    provider2 = Provider()
    with raises(InjectException, match="Already injected"):
        configure(provider=provider2)

    # Clean up state
    Container.clear()
