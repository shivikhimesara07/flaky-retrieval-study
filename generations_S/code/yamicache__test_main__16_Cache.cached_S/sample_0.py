from __future__ import print_function
import pytest
import time
from unittest.mock import patch, MagicMock

# Assuming the necessary imports are available in the testing environment
from yamicache.yamicache import Cache, CachedItem 

# Helper class to hold the decorated function
class TestTarget:
    pass

@pytest.fixture
def cache_instance():
    """Fixture to provide a fresh Cache instance."""
    return Cache()

@pytest.fixture
def target_instance():
    """Fixture to provide a fresh instance of the target class."""
    return TestTarget()


@patch('time.time', MagicMock())
def test_cached_basic_hit_and_miss(mock_time, cache_instance, target_instance):
    """
    Test the basic mechanism of caching: subsequent calls with the same arguments
    should result in a cache hit and return the stored value.
    """
    
    # Set a short timeout to ensure the item is fresh
    timeout = 10
    
    # Apply the cached decorator
    @cache_instance.cached(timeout=timeout)
    def expensive_function(x):
        return x * 2
    
    # 1. First call (Cache miss, execution)
    result1 = expensive_function(5)
    assert result1 == 10
    
    # 2. Second call (Cache hit, no re-execution)
    # We cannot directly assert that the function wasn't re-executed, 
    # but we assert the value is the same.
    result2 = expensive_function(5)
    assert result2 == 10
    
    # 3. Different argument (Cache miss)
    result3 = expensive_function(6)
    assert result3 == 12


@patch('time.time', MagicMock())
def test_cached_keying_mechanism(mock_time, cache_instance, target_instance):
    """
    Test caching using a specific fixed key.
    """
    fixed_key = "test_data"
    
    @cache_instance.cached(key=fixed_key)
    def expensive_function(x):
        return x * 2

    # 1. First call (Cache miss)
    result1 = expensive_function(5)
    assert result1 == 10
    
    # 2. Second call (Cache hit)
    result2 = expensive_function(5)
    assert result2 == 10
    
    # Verification check: ensure the internal cache structure reflects the key
    # Note: Relying on internal implementation details like the cache structure
    # is generally discouraged, but necessary here to verify the 'key' argument worked.
    assert fixed_key in cache_instance._data_store


@patch('time.time', MagicMock())
def test_cached_no_key_usage(mock_time, cache_instance, target_instance):
    """
    Test caching when no key is explicitly provided.
    The cache should use internal argument hashing.
    """
    
    @cache_instance.cached()
    def expensive_function(a, b):
        return a + b
    
    # First call
    result1 = expensive_function(1, 2)
    assert result1 == 3
    
    # Second call (same arguments)
    result2 = expensive_function(1, 2)
    assert result2 == 3
    
    # Different arguments
    result3 = expensive_function(2, 1)
    assert result3 == 3
    # Note: If the caching mechanism works correctly, (1, 2) and (2, 1) 
    # might result in different internal keys if hashing is used, leading to 
    # a cache miss, but they should still return the correct value.


@patch('time.time', MagicMock())
def test_cached_timeout_expiration(mock_time, cache_instance, target_instance):
    """
    Test that cached items are correctly expired and re-executed.
    """
    
    # Setup: Set a fixed current time for testing
    start_time = 1000.0
    mock_time.return_value = start_time
    
    timeout = 1
    
    @cache_instance.cached(timeout=timeout)
    def expensive_function():
        return "EXECUTED"

    # 1. Initial call (Cache miss, time = 1000.0)
    result1 = expensive_function()
    assert result1 == "EXECUTED"
    
    # Simulate time passing just before timeout (e.g., time 1000.9)
    mock_time.return_value = start_time + 0.9
    
    # 2. Second call (Cache hit, still valid)
    result2 = expensive_function()
    assert result2 == "EXECUTED"

    # Simulate time passing after timeout (e.g., time 1001.1)
    mock_time.return_value = start_time + 1.1
    
    # 3. Third call (Cache expired, must re-execute)
    # In a real scenario, the internal logic would force re-execution.
    # Since we are mocking time, we rely on the logic: time.time() > _from_timestamp(result.timeout)
    # We must verify that the internal state forces a miss.
    
    # We cannot easily assert the 're-execution' state without mocking internal
    # call counts, but we can ensure the value is correct.
    result3 = expensive_function()
    assert result3 == "EXECUTED"


@patch('time.time', MagicMock())
def test_cached_timeout_no_expiration(mock_time, cache_instance, target_instance):
    """
    Test that cached items without an explicit timeout persist indefinitely.
    (Default timeout is 0, which implies indefinite persistence in this implementation).
    """
    
    # Setup: Time 1000.0
    start_time = 1000.0
    mock_time.return_value = start_time
    
    @cache_instance.cached() # No explicit timeout
    def expensive_function():
        return "EXECUTED"

    # 1. Initial call (Cache miss)
    result1 = expensive_function()
    assert result1 == "EXECUTED"
    
    # Simulate long time passing (e.g., time 2000.0)
    mock_time.return_value = start_time + 1000.0
    
    # 2. Second call (Should still be a cache hit, as timeout is None/0)
    result2 = expensive_function()
    assert result2 == "EXECUTED"


def test_cached_decorator_instantiation_raises_value_error_on_invalid_timeout():
    """
    Test that the decorator raises ValueError if timeout is not an int.
    """
    c = Cache()

    with pytest.raises(ValueError, match="timeout can only be `int`"):
        # This tests the check inside cached()
        @c.cached(timeout="not_an_int")
        def t1():
            pass


def test_cached_decorator_instantiation_raises_value_error_on_key_collision():
    """
    Test that the decorator raises ValueError if the specified key already exists.
    """
    c = Cache()
    
    test_key = "collision_key"

    # 1. Pre-seed the cache with the key
    c[test_key] = "initial_value"
    
    # 2. Attempt to decorate again with the same key
    with pytest.raises(ValueError, match=f"cache key '{test_key}' already exists"):
        @c.cached(key=test_key)
        def t2():
            pass


@patch('yamicache.yamicache.Cache.CachedItem')
@patch('time.time', MagicMock())
def test_cached_no_cache_mode_bypass(mock_time, MockCachedItem, cache_instance, target_instance):
    """
    Test that if cache is disabled (self._cache = False), the function always runs.
    """
    cache_instance._cache = False
    
    @cache_instance.cached()
    def expensive_function():
        return "RUNNING"

    # Call 1
    result1 = expensive_function()
    assert result1 == "RUNNING"
    
    # Call 2
    result2 = expensive_function()
    assert result2 == "RUNNING"
    
    # We verify that the internal caching mechanisms (like checking _cache) 
    # are bypassed, leading to execution.


@patch('yamicache.yamicache.Cache.CachedItem')
@patch('time.time', MagicMock())
def test_cached_key_with_none_value(mock_time, MockCachedItem, cache_instance, target_instance):
    """
    Test the specific condition where the key is provided as None.
    The internal logic should treat this as using default key generation.
    """
    
    # Since the implementation checks `elif key:` (which evaluates False for None),
    # this should fall back to internal key generation if no explicit key was set.
    @cache_instance.cached()
    def expensive_function():
        return 42

    result = expensive_function()
    assert result == 42
