import pytest
from typing import Optional, NoReturn

# We need to import the components from pythondi.
# We assume that pythondi exposes the necessary classes and exceptions.
from pythondi import configure, Container, Provider, InjectException, _LOCK

# We will use pytest's mechanism to manipulate global state if needed,
# but for these tests, controlling the state of Container before the call is sufficient.

def test_configure_successful_initial_injection():
    """
    Tests that configure successfully sets the provider when the container is empty.
    """
    # 1. Ensure the container is clean before the test starts.
    Container.clear()
    assert Container.get() is None

    # 2. Create a fresh provider instance
    test_provider = Provider()

    # 3. Execute the function under test
    # configure must return NoReturn, so we don't expect a return value.
    try:
        configure(test_provider)
    except InjectException as e:
        pytest.fail(f"configure raised InjectException unexpectedly: {e}")

    # 4. Assert that the provider was successfully set in the container
    assert Container.get() == test_provider

def test_configure_raises_exception_when_already_configured():
    """
    Tests that configure raises InjectException when the container already holds a provider.
    """
    # 1. Set up the initial state: Container is already configured.
    initial_provider = Provider()
    Container.set(provider=initial_provider)
    assert Container.get() is not None

    # 2. Create a new provider that should fail the injection
    new_provider = Provider()

    # 3. Assert that calling configure raises the specific exception
    with pytest.raises(InjectException) as excinfo:
        configure(new_provider)

    # 4. Assert the exception message is correct
    assert "Already injected" in str(excinfo.value)

def test_configure_is_deterministic_independent_of_order():
    """
    Ensures that the state transitions are predictable regardless of previous test runs.
    (This test primarily verifies the logic paths in isolation.)
    """
    # Setup: Container is clean
    Container.clear()
    p1 = Provider()

    # First call (success)
    configure(p1)
    assert Container.get() == p1

    # Second call (failure)
    p2 = Provider()
    with pytest.raises(InjectException):
        configure(p2)

    # Assert that the container state remains the original (p1) even after the failure attempt.
    assert Container.get() == p1
