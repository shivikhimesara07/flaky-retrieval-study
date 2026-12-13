from pytest import raises
from pythondi import (
    configure,
    Provider,
    InjectException,
    Container,
    # Assuming _LOCK is accessible or handled by mock/setup if needed,
    # but we test the observable behavior which is the state change.
)
import threading
import time

def setup_provider() -> Provider:
    """Helper function to create a configured provider."""
    p = Provider()
    # Add some binding to make the configuration meaningful
    p.bind(int, lambda: 100)
    return p

def test_configure_successful_initialization():
    """
    Tests that configure successfully sets the provider when the container is empty.
    """
    # Ensure container is clear before starting
    # (A mechanism like configure_after_clear might exist, but we rely on the state check)
    Container.clear()

    provider = setup_provider()
    configure(provider=provider)

    # Assert the state change
    configured_provider = Container.get()
    assert configured_provider is not None
    assert configured_provider is provider

def test_configure_raises_when_already_configured():
    """
    Tests that calling configure a second time raises InjectException.
    """
    # 1. Initial successful configuration
    p1 = setup_provider()
    configure(provider=p1)

    # 2. Attempt second configuration
    p2 = Provider()
    with raises(InjectException, match="Already injected"):
        configure(provider=p2)

def test_configure_thread_safety_mechanism():
    """
    Tests the race condition protection mechanism (the lock) by simulating
    multiple threads attempting configuration simultaneously.
    Only one thread should succeed.
    """
    # This test relies on the implementation using a lock (_LOCK).
    # We simulate the race condition by having multiple threads run the function.

    def attempt_configure(p: Provider):
        try:
            configure(provider=p)
            return True
        except InjectException:
            # Expected for subsequent threads
            return False
        except Exception as e:
            # Unexpected exceptions
            raise e

    p_test = Provider()
    threads = []
    results = []

    # Start multiple threads attempting configuration
    for _ in range(10):
        thread = threading.Thread(target=lambda: results.append(attempt_configure(p_test)))
        threads.append(thread)
        thread.start()

    # Wait for all threads to complete
    for thread in threads:
        thread.join()

    # Check the final state of the container
    final_state = Container.get()

    # Assertion 1: Exactly one thread must have succeeded (i.e., the container is set)
    assert final_state is not None

    # Assertion 2: The total number of successful attempts should be exactly one
    success_count = sum(results)
    assert success_count == 1
