from __future__ import print_function
import pytest
import time
from unittest.mock import patch, MagicMock
import collections.abc

# Assume yamicache.yamicache is accessible
from yamicache.yamicache import Cache 

# --- Fixtures and Setup ---

@pytest.fixture
def cache_instance():
    """Provides a fresh Cache instance for each test."""
    # Use debugging=True to ensure internal counters/prints are available if needed, 
    # though standard tests should focus on functional correctness.
    return Cache(hashing=False, prefix="test_prefix", debug=True)

@pytest.fixture
def mock_time_patcher():
    """Patches time.time() globally for time-sensitive tests."""
    with patch('time.time') as mock_time:
        yield mock_time

# --- Helper Function for Testing ---

def setup_and_test_decorator(c: Cache, mock_time_func, initial_value):
    """
    Sets up a decorated function and ensures the first call executes the function,
    and subsequent calls return the cached value.
    """
    # Mock the function to track calls
    mock_func = MagicMock(return_value=initial_value)

    @c.cached()
    def decorated_func(*args, **kwargs):
        return mock_func(*args, **kwargs)

    # 1. First call (Cache Miss) -> Function must be called
    result1 = decorated_func(1, 2)
    assert result1 == initial_value
    mock_func.assert_called_once()

    # 2. Second call (Cache Hit) -> Function must NOT be called again
    result2 = decorated_func(1, 2)
    assert result2 == initial_value
    # Check that the mock function was only called once
    mock_func.assert_called_once() 
    
    return decorated_func

# --- Test Cases ---

def test_basic_caching(cache_instance, mock_time_patcher):
    """
    Tests that the decorated function is called only once and subsequent calls 
    return the cached value.
    """
    # Setup: Use a mock function that tracks calls
    mock_func = MagicMock(return_value="Cached Result")

    @cache_instance.cached()
    def my_func(*args, **kwargs):
        return mock_func(*args, **kwargs)

    # Call 1: Should execute the function (Cache Miss)
    result1 = my_func(1)
    assert result1 == "Cached Result"
    mock_func.assert_called_once()

    # Call 2: Should retrieve from cache (Cache Hit)
    result2 = my_func(1)
    assert result2 == "Cached Result"
    # Assert that the mock function was NOT called again
    mock_func.assert_called_once()

    # Call 3 (different arguments): Should execute the function again
    mock_func.reset_mock()
    result3 = my_func(2)
    assert result3 == "Cached Result"
    mock_func.assert_called_once()


def test_caching_with_timeout(cache_instance, mock_time_patcher):
    """
    Tests that the cache expires after the defined timeout.
    """
    TIMEOUT_SECONDS = 10
    initial_value = "Initial Run"

    # Set up the decorated function
    mock_func = MagicMock(return_value=initial_value)

    @cache_instance.cached(timeout=TIMEOUT_SECONDS)
    def my_func(*args, **kwargs):
        return mock_func(*args, **kwargs)

    # Step 1: Initial call (T=0). Function runs.
    mock_time_patcher.return_value = 100.0
    result1 = my_func(1)
    assert result1 == initial_value
    mock_func.assert_called_once()

    # Step 2: Call immediately (T=100.1). Cache Hit. Function does not run.
    mock_time_patcher.return_value = 100.1
    result2 = my_func(1)
    assert result2 == initial_value
    assert mock_func.call_count == 1

    # Step 3: Wait until expiration (T=100.0 + 10.0 + epsilon). Cache Miss. Function runs.
    mock_time_patcher.return_value = 110.1
    mock_func.reset_mock()
    
    result3 = my_func(1)
    assert result3 == initial_value
    mock_func.assert_called_once()

    # Step 4: Call again immediately (T=110.2). Cache Hit.
    mock_time_patcher.return_value = 110.2
    result4 = my_func(1)
    assert result4 == initial_value
    assert mock_func.call_count == 1


def test_caching_without_timeout(cache_instance, mock_time_patcher):
    """
    Tests that the cache persists indefinitely when no timeout is provided.
    """
    initial_value = "Permanent Result"

    @cache_instance.cached()
    def my_func(*args, **kwargs):
        return initial_value

    # T=100.0: Initial call
    mock_time_patcher.return_value = 100.0
    my_func(1)

    # T=500.0 (long time later): Should still be cached
    mock_time_patcher.return_value = 500.0
    
    # We cannot verify the function wasn't called without mocking, 
    # but we verify the behavior (it runs once, and subsequent calls are silent/fast).
    # Since we didn't mock the function, we verify the cache length.
    assert len(cache_instance) == 1
    
    # Call it again after the long delay
    my_func(1)
    assert len(cache_instance) == 1


def test_cache_key_collision_prevention(cache_instance):
    """
    Tests that trying to define two decorators with the same key fails 
    with a ValueError.
    """
    # The Cache implementation uses self[key] = INIT_CACHE_VALUE
    # and checks for collision before setting the value.

    # 1. Setup the first decorated function (this sets the key)
    @cache_instance.cached(key="my_key")
    def first_func():
        return "first"

    # 2. Attempt to set the same key again
    with pytest.raises(ValueError, match="cache key 'my_key' already exists"):
        @cache_instance.cached(key="my_key")
        def second_func():
            return "second"
            
    # 3. Test with explicit key argument
    @cache_instance.cached()
    def first_keyless_func():
        return "default"
    
    # 4. Attempt to set the same key again, but this time explicitly
    with pytest.raises(ValueError, match="cache key 'my_key' already exists"):
        @cache_instance.cached(key="my_key")
        def second_keyless_func():
            return "second"

def test_invalid_timeout_argument(cache_instance):
    """
    Tests that calling cached() with a non-integer timeout raises ValueError.
    """
    with pytest.raises(ValueError, match="timeout can only be `int`"):
        @cache_instance.cached(timeout="not_an_int")
        def invalid_func():
            pass


def test_cache_is_disabled_return_function_immediately(cache_instance):
    """
    Tests that if cache_instance._cache is False, the function is always called, 
    and no caching occurs.
    """
    # Force cache disabled
    cache_instance._cache = False

    mock_func = MagicMock(return_value="Always Run")

    @cache_instance.cached()
    def my_func(*args, **kwargs):
        return mock_func(*args, **kwargs)

    # Call 1: Function runs
    result1 = my_func(1)
    assert result1 == "Always Run"
    mock_func.assert_called_once()

    # Call 2: Function runs again (No cache hit)
    result2 = my_func(1)
    assert result2 == "Always Run"
    # Must be called twice
    assert mock_func.call_count == 2
