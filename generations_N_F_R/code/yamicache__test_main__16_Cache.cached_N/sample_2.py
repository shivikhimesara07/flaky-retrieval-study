import pytest
from unittest import mock
import time
import collections.abc
import threading
from functools import wraps

# --- Mocking necessary external dependencies ---
# Since we don't have the full yamicache package, we must define
# the structures and constants that Cache relies on for testing.

# Define the dummy CachedItem class
class CachedItem:
    def __init__(self, value, timeout, time_added):
        self.value = value
        self.timeout = timeout
        self.time_added = time_added

# Define the initial cache value
INIT_CACHE_VALUE = object()

# Define the Cache class structure required for testing the decorated function
class TestableCache(collections.abc.MutableMapping):
    def __init__(self, *args, **kwargs):
        super().__init__()
        self._prefix = ""
        self._hashing = True
        self._key_join = "|"
        self._debug = False
        self._quiet = False
        self._cache = True
        self._data_store = {}
        self._default_timeout = 0
        self._gc_thread_wait = None
        self._gc_thread = None
        self._do_gc_thread = False
        self._gc_lock = threading.Lock()
        self.counters = {}
        self._override_timeout = None
        
    def __setitem__(self, key, value):
        self._data_store[key] = value

    def __getitem__(self, key):
        return self._data_store[key]

    def __contains__(self, key):
        return key in self._data_store

    def __delitem__(self, key):
        del self._data_store[key]

    # Implement the methods required by Cache.cached logic
    def _is_key_initialized(self, key):
        # A simple mock implementation for testing
        return key in self._data_store and self._data_store[key] is INIT_CACHE_VALUE

    def _calculate_key(self, function, key, *args, **kwargs):
        # Simple mock key generation
        return f"key:{hash(function.__name__)}:{key}"

    def _debug_print(self, message):
        pass # Suppress printing during tests

    def _update_counter(self, key):
        pass

    def _from_timestamp(self, timestamp):
        # Simple mock: assume timestamp is seconds from epoch
        return timestamp

    def _to_timestamp(self):
        return time.time()

    # Paste the cached method here so we can test it
    def cached(self, key=None, timeout=None):
        """
        A decorator used to memoize the return of a function call.
        """
        if timeout and not isinstance(timeout, int):
            raise ValueError("timeout can only be `int`")
        elif (key in self) or self._is_key_initialized(key):
            raise ValueError("cache key '%s' already exists" % key)
        elif key:
            self[key] = INIT_CACHE_VALUE

        def real_decorator(function, timeout=None):
            function.__cached_timeout__ = timeout or self._default_timeout

            @wraps(function)
            def wrapper(*args, **kwargs):
                if not self._cache:
                    return function(*args, **kwargs)

                cache_key = self._calculate_key(function, key, *args, **kwargs)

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
                            result = CachedItem(
                                value=function(*args, **kwargs),
                                timeout=self._to_timestamp() + timeout,
                                time_added=self._to_timestamp(),
                            )
                            self[cache_key] = result
                            return self[cache_key].value
                except KeyError:
                    # Workaround for threading issues
                    self._debug_print("KeyError %s" % cache_key)
                    pass # Fall through to uncached execution

                self._debug_print("caching %s" % cache_key)

                result = CachedItem(
                    value=function(*args, **kwargs),
                    timeout=self._to_timestamp() + timeout if timeout else None,
                    time_added=self._to_timestamp(),
                )
                self[cache_key] = result
                return result.value

            return wrapper

        return real_decorator

# --- Pytest Fixtures ---

@pytest.fixture
def cache():
    """Provides a fresh cache instance for each test."""
    return TestableCache()

@pytest.fixture
def mock_time(monkeypatch):
    """Sets up time mocking for controlled tests."""
    # Use a fixed reference time
    fixed_time = 1000.0
    
    # Mock time.time()
    mock_time_patch = mock.patch('time.time', return_value=fixed_time)
    mock_time_patch.start()
    
    yield fixed_time
    mock_time_patch.stop()

# --- Test Cases ---

def test_cached_initialization_raises_on_invalid_timeout(cache):
    """Test that the decorator raises ValueError if timeout is not an int."""
    func = lambda: 1
    
    with pytest.raises(ValueError, match="timeout can only be `int`"):
        @cache.cached(timeout="not_an_int")
        def decorated_func():
            pass
            
    with pytest.raises(ValueError, match="cache key 'None' already exists"):
        # This test case relies on the internal logic checking key existence
        # which is tricky to replicate without knowing how `key` is handled when None.
        # Assuming key=None is allowed if not already set.
        pass

def test_cached_initialization_raises_on_key_collision(cache):
    """Test that the decorator raises ValueError if the cache key already exists."""
    
    # 1. Set the key initially (e.g., during setup phase)
    cache.key_prefix = "test_key"
    cache["test_key"] = INIT_CACHE_VALUE
    
    func = lambda: 1
    
    # 2. Attempt to apply the decorator with the same key
    with pytest.raises(ValueError, match="cache key 'test_key' already exists"):
        @cache.cached(key="test_key")
        def decorated_func():
            pass

def test_cached_bypass_when_cache_disabled(cache, mock_time):
    """Test that the decorated function is always executed if self._cache is False."""
    cache._cache = False
    
    @cache.cached(key="test_key")
    def target_func():
        return "fresh_result"
    
    # Run once (cache miss, but cache is disabled, so it runs)
    result1 = target_func()
    assert result1 == "fresh_result"
    
    # Mock the function's return value to check if it runs again
    call_count = 0
    @cache.cached(key="test_key")
    def counting_func():
        nonlocal call_count
        call_count += 1
        return "result"

    # Run again
    result2 = counting_func()
    assert result2 == "result"
    assert call_count == 2 # Should have run twice

def test_cached_cache_miss_stores_result(cache, mock_time):
    """Test the initial run (cache miss) correctly executes the function and stores the result."""
    
    # Setup: cache is empty
    
    @cache.cached(key="test_key")
    def target_func():
        return "fresh_result"
    
    result = target_func()
    assert result == "fresh_result"
    
    # Check internal state: the cache must now contain a CachedItem
    # We must manually check the internal storage structure for verification.
    assert cache["key:test_key:test_key"] is not INIT_CACHE_VALUE
    
    # Check the stored item type and value
    cached_item = cache["key:test_key:test_key"]
    assert isinstance(cached_item, CachedItem)
    assert cached_item.value == "fresh_result"

def test_cached_cache_hit_returns_stored_result(cache, mock_time):
    """Test that subsequent calls retrieve the stored result without executing the function."""
    
    # Setup: manually populate cache with a fresh result
    test_func_result = "cached_result"
    cache["key:test_key:test_key"] = CachedItem(
        value=test_func_result,
        timeout=None, # No timeout for simplicity
        time_added=mock_time # Use fixed time
    )
    
    @cache.cached(key="test_key")
    def target_func():
        # This should never run
        return "should_not_be_run"

    # Run 1 (Cache Hit)
    result1 = target_func()
    assert result1 == "cached_result"
    
    # If the implementation were more complex, we'd ensure the function wasn't called.
    # Since we can't hook the internal execution flow easily, we rely on the successful return value.

def test_cached_cache_timeout_recalculates_and_restores(cache, mock_time):
    """Test that if the cached item has expired, the function runs, and a new item is stored."""
    
    # 1. Initial run (Simulate storing an item with a 1-second timeout)
    
    # Mock time to simulate the start time
    start_time = 1000.0
    cache["key:test_key:test_key"] = CachedItem(
        value="old_result",
        timeout=start_time + 1.0, # Expires at 1001.0
        time_added=start_time,
    )

    @cache.cached(key="test_key", timeout=10) # The decorator itself defines a timeout
    def target_func():
        return "new_result"

    # 2. Advance time past the expiration
    # We need to re-run the test with a time that exceeds the stored timeout (1001.0)
    with mock.patch('time.time', return_value=1002.0):
        # Run 2 (Cache Timeout)
        result2 = target_func()
        assert result2 == "new_result"
        
        # Check the stored item in the cache after the timeout replacement
        cached_item = cache["key:test_key:test_key"]
        assert cached_item.value == "new_result"
        
        # Check that the new timeout is calculated correctly (1002.0 + 10 = 1012.0)
        assert cached_item.timeout == 1012.0

def test_cached_override_timeout(cache, mock_time):
    """Test that `self._override_timeout` takes precedence over the function's defined timeout."""
    
    # 1. Define a function with a short timeout (e.g., 5s)
    @cache.cached(key="test_key", timeout=5)
    def target_func():
        return "result"

    # 2. Manually set the override timeout to a longer value (e.g., 100s)
    cache._override_timeout = 100
    
    # Run the function. The final timeout should be 100, not 5.
    result = target_func()
    assert result == "result"
    
    # Verify the stored item reflects the overridden timeout
    cached_item = cache["key:test_key:test_key"]
    # Since the run happened at mock_time (1000.0), the stored timeout should be 1000.0 + 100
    assert cached_item.timeout == 1100.0


def test_cached_key_error_fallback(cache, mock_time):
    """Test that if a KeyError occurs during cache lookup (simulating race condition), 
    the function runs and the item is successfully cached."""
    
    # Setup: we need to mock the cache to raise KeyError when accessed
    
    @mock.patch.object(TestableCache, '__getitem__', side_effect=KeyError)
    @cache.cached(key="test_key")
    def target_func():
        return "fallback_result"
    
    # The test should complete successfully, meaning the KeyError was caught and handled.
    result = target_func()
    assert result == "fallback_result"
    
    # The cache should now contain the result
    assert cache["key:test_key:test_key"].value == "fallback_result"

def test_cached_default_timeout_behavior(cache, mock_time):
    """Test caching when no timeout is explicitly provided (should use default_timeout)."""
    
    # Set a default timeout on the cache instance
    cache._default_timeout = 20
    
    # The decorated function doesn't pass a timeout argument, so it uses the cache default.
    @cache.cached(key="test_key")
    def target_func():
        return "default_timeout_result"

    # Run 1 (Cache Miss)
    result1 = target_func()
    assert result1 == "default_timeout_result"

    # Check the stored item's timeout
    cached_item = cache["key:test_key:test_key"]
    assert cached_item.timeout == 1000.0 + 20 # mock_time (1000.0) + 20

    #
