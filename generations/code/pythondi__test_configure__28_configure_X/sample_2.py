from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
)

def test_configure_successfully_configures_provider():
    """Tests that configure successfully sets the provider into the container."""
    # Ensure a clean state before starting
    Container.clear()

    provider = Provider()
    
    # Action
    configure(provider=provider)

    # Assert
    injected_provider = Container.get()
    assert injected_provider is not None
    assert isinstance(injected_provider, Provider)
    assert injected_provider is provider
    
    # Cleanup
    Container.clear()


def test_configure_raises_injectexception_if_already_configured():
    """Tests that calling configure a second time raises InjectException."""
    Container.clear()

    # 1. Initial successful configuration
    provider1 = Provider()
    configure(provider=provider1)
    assert Container.get() is provider1

    # 2. Attempt to configure again with a different provider
    provider2 = Provider()
    
    with raises(InjectException) as excinfo:
        configure(provider=provider2)
        
    # Assert the specific message is raised
    assert "Already injected" in str(excinfo.value)
    
    # Ensure the container state did not change during the failed attempt
    assert Container.get() is provider1
    
    # Cleanup
    Container.clear()
