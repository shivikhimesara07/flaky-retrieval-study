import pytest
import time
from unittest.mock import patch, MagicMock
import collections.abc
import typing

# Mocking necessary external components that are assumed to exist in yamicache
# Since we don't have the full yamicache implementation, we mock the internal components
# that the 'cached' method relies on.

# --- Mock Classes/Constants ---

# Assuming INIT_CACHE_VALUE is some sentinel value
INIT_CACHE_VALUE = object()

class CachedItem:
    def __init__(self, value, timeout, time_added):
        self.value = value
        self.timeout = timeout
        self.time_added = time_added

# Mock the Cache class structure to allow testing the `cached` method
# We need to simulate the internal methods and attributes used by `cached`.
class MockCache(collections.abc.MutableMapping):
    def __init__(self, prefix=None, hashing=True, debug=False, default_timeout=0):
        self._prefix = prefix or ""
        self._hashing = hashing
        self._key_join = "|"
        self._debug = debug
        self._quiet = False
        self._cache = True
        self._data_store = {}
        self._default_timeout = default_timeout
        self._override_timeout = None
        self.counters = {}

    # MutableMapping methods
    def __setitem__(self, key, value):
        self._data_store[key] = value
    def __getitem__(self, key):
        return self._data_store[key]
    def __len__(self):
        return len(self._data_store)
    def __contains__(self, key):
        return key in self._data_store
    def clear(self):
        self._data_store.clear()

    # Helper methods used by `cached` (must be implemented for testing)
    def _is_key_initialized(self, key):
        return key is INIT_CACHE_VALUE

    def _calculate_key(self, function, key, *args, **kwargs):
        # Simple mock key calculation
        return f"{function.__name__}_{key}_{hash(tuple(args))}..."

    def _from_timestamp(self, timestamp):
        return timestamp # Mock implementation

    def _to_timestamp(self):
        return time.time() # Mock implementation

    def _debug_print(self, message):
        pass # Silent mock

    def _update_counter(self, key):
        pass # Silent mock

    def cached(self, key=None, timeout=None):
        """
        The method under test. Copied here for context.
        """
        if timeout and not isinstance(timeout, int):
            raise ValueError("timeout can only be `int`")
        elif (key in self) or self._is_key_initialized(key):
            raise ValueError("cache key '%s' already exists" % key)
        elif key:
            self[key] = INIT_CACHE_VALUE

        def real_decorator(function, timeout=timeout):
            function.__cached_timeout__ = timeout or self._default_timeout

            @wraps(function)
            def wrapper(*args, **kwargs):
                # Check the timeout here, since this is the call and not the
                # instantiation.

                if not self._cache:
                    return function(*args, **kwargs)

                cache_key = self._calculate_key(function, key, *args, **kwargs)

                # Let `override_timeout` do its thing
                if self._override_timeout is not None:
                    timeout = self._override_timeout
                else:
                    timeout = function.__cached_timeout__

                try:
                    if cache_key in self and (self[cache_key] is not INIT_CACHE_VALUE):
                        result = self[cache_key]
                        if (not result.timeout) or (
                            result.timeout
                            and (time.time() <= self._from_timestamp(result.timeout))
                        ):
                            self._debug_print("cache hit : %s" % cache_key)
                            self._update_counter(cache_key)
                            return result.value
                        elif result.timeout and (
                            time.time() > self._from_timestamp(result.timeout)
                        ):
                            self._debug_print("cache timeout: %s" % cache_key)
                            # Note: In the original code, this branch re-calculates the result
                            # and stores a new CachedItem, which is complex. We simulate the logic.
                            result = CachedItem(
                                value=function(*args, **kwargs),
                                timeout=self._to_timestamp(time.time() + timeout)
                                if timeout
                                else 0,
                                time_added=self._to_timestamp(),
                            )
                            self[cache_key] = result
                            return self[cache_key].value
                except KeyError:  # pragma: nocover
                    # Workaround for threading issues
                    self._debug_print("KeyError %s" % cache_key)

                self._debug_print("caching %s" % cache_key)

                result = CachedItem(
                    value=function(*args, **kwargs),
                    timeout=self._to_timestamp(time.time() + timeout)
                    if timeout
                    else None,
                    time_added=self._to_timestamp(),
                )
                self[cache_key] = result
                return result.value

            return wrapper

        return real_decorator

# --- Setup ---
from functools import wraps

# Pytest fixture for a basic cache instance
@pytest.fixture
def cache():
    return MockCache(prefix="test")

# --- Tests ---

def test_cached_decorator_basic_caching(cache):
    """Test that the function result is cached and subsequent calls are hits."""
    call_count = 0

    @cache.cached()
    def expensive_func(x):
        nonlocal call_count
        call_count += 1
        return x * 2

    # 1. First call (Miss - function runs)
    result1 = expensive_func(5)
    assert result1 == 10
    assert call_count == 1

    # 2. Second call (Hit - function should not run)
    result2 = expensive_func(5)
    assert result2 == 10
    assert call_count == 1

    # 3. Call with different arguments (Miss - new key)
    result3 = expensive_func(10)
    assert result3 == 20
    assert call_count == 2

def test_cached_decorator_timeout_expiration(cache):
    """Test that cached items expire after the specified timeout."""

    # Setup time control
    start_time = 1000.0
    
    # Mock time functions
    with patch('time.time', return_value=start_time) as mock_time:
        
        @cache.cached(timeout=5)
        def expensive_func(x):
            return x * 2

        # 1. First call (Miss, caches for 5s)
        result1 = expensive_func(5)
        assert result1 == 10

        # 2. Check immediately (Hit)
        with patch('time.time', return_value=start_time + 1):
            result2 = expensive_func(5)
            assert result2 == 10

        # 3. Wait until timeout expires (6 seconds later)
        expiry_time = start_time + 5
        
        with patch('time.time', return_value=expiry_time + 1):
            # 4. Call after timeout (Miss - function runs again)
            result3 = expensive_func(5)
            assert result3 == 10
            
            # Verify that the new cache entry was created
            cache_key = cache._calculate_key(expensive_func, None, 5)
            cached_item = cache[cache_key]
            
            # Check if the new item has a timeout based on the current time
            expected_new_timeout = mock_time.return_value + 5
            assert cached_item.timeout == expected_new_timeout

def test_cached_decorator_no_timeout_persistence(cache):
    """Test that cached items persist indefinitely if no timeout is specified."""
    start_time = 1000.0

    with patch('time.time', return_value=start_time):
        @cache.cached()
        def expensive_func(x):
            return x * 2

        # 1. First call (Miss)
        expensive_func(5)

        # 2. Advance time significantly
        with patch('time.time', return_value=start_time + 100):
            # 3. Second call (Hit - should still work)
            result = expensive_func(5)
            assert result == 10
            
            # Check the cached item (should have timeout=None)
            cache_key = cache._calculate_key(expensive_func, None, 5)
            cached_item = cache[cache_key]
            assert cached_item.timeout is None


def test_cached_decorator_key_conflict_raises_error(cache):
    """Test that calling cached() with a key that already exists raises ValueError."""
    
    # 1. Set the initial key
    cache.cached(key="test_key")

    # 2. Attempt to set the same key again
    with pytest.raises(ValueError) as excinfo:
        @cache.cached(key="test_key")
        def dummy_func():
            pass
            
    assert "cache key 'test_key' already exists" in str(excinfo.value)

def test_cached_decorator_invalid_timeout_type(cache):
    """Test that non-integer timeouts raise ValueError."""
    
    with pytest.raises(ValueError) as excinfo:
        @cache.cached(timeout="five")
        def dummy_func():
            pass
    assert "timeout can only be `int`" in str(excinfo.value)

def test_cached_decorator_no_caching_mode(cache):
    """Test behavior when the cache is explicitly disabled."""
    
    # Set internal flag to prevent caching
    cache._cache = False

    call_count = 0
    @cache.cached()
    def expensive_func(x):
        nonlocal call_count
        call_count += 1
        return x * 2

    # First call (Should run function and return result)
    result1 = expensive_func(5)
    assert result1 == 10
    assert call_count == 1

    # Second call (Should run function again because caching is disabled)
    result2 = expensive_func(5)
    assert result2 == 10
    assert call_count == 2
    
    # Ensure cache length remains 0 (or rather, the item is not stored)
    assert len(cache) == 0

def test_cached_decorator_default_timeout_usage(cache):
    """Test that the decorator uses default_timeout if no timeout is provided."""
    DEFAULT_TIMEOUT = 10
    
    # Initialize cache with a default timeout
    c = MockCache(default_timeout=DEFAULT_TIMEOUT)

    call_count = 0
    
    @c.cached()
    def expensive_func(x):
        nonlocal call_count
        call_count += 1
        return x * 2

    # 1. First call (Miss, sets timeout to 10)
    expensive_func(5)

    # 2. Check immediately (Hit)
    with patch('time.time', return_value=time.time() + 1):
        result = expensive_func(5)
        assert result == 10
        
        # Verify the cached item has the default timeout
        cache_key = c._calculate_key(expensive_func, None, 5)
        cached_item = c[cache_key]
        assert cached_item.timeout is not None
        assert cached_item.timeout == c._to_timestamp(time.time() + DEFAULT_TIMEOUT)
