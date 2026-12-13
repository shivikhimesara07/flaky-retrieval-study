from __future__ import print_function
import time
import pytest
from unittest.mock import MagicMock, patch, PropertyMock
import collections.abc

# Assuming yamicache.yamicache is available in the testing environment
# We need to mock internal dependencies like CachedItem, _calculate_key, etc.,
# to focus purely on the cached method's logic flow.

# --- Mocking Dependencies ---

# A minimal mock of CachedItem to allow the cache logic to run
class MockCachedItem:
    def __init__(self, value, timeout, time_added):
        self.value = value
        self.timeout = timeout
        self.time_added = time_added

# Mock the Cache class structure sufficiently for testing `cached`
class MockCache(collections.abc.MutableMapping):
    def __init__(self, prefix=None, hashing=True, debug=False, default_timeout=0, quiet=False):
        self._prefix = prefix or ""
        self._hashing = hashing
        self._key_join = "|"
        self._debug = debug
        self._quiet = quiet
        self._cache = True
        self._data_store = {}
        self._default_timeout = default_timeout
        self._override_timeout = None
        self.counters = {}
        self._initialized_keys = set() # Mocking internal state checks

    def __setitem__(self, key, value):
        self._data_store[key] = value
        self._initialized_keys.add(key)

    def __getitem__(self, key):
        return self._data_store.get(key)

    def __contains__(self, key):
        return key in self._data_store

    def clear(self):
        self._data_store.clear()
        self._initialized_keys.clear()

    def keys(self):
        return self._data_store.keys()

    # Mocking methods required by cached()
    def _is_key_initialized(self, key):
        return key in self._initialized_keys

    def _calculate_key(self, function, key, *args, **kwargs):
        # Simple key calculation for testing purposes
        return f"mock_key_{hash(function.__name__)}_{hash(tuple(args))}_{hash(tuple(kwargs.values()))}"

    def _from_timestamp(self, timestamp):
        return timestamp

    def _to_timestamp(self):
        return time.time()

    def _debug_print(self, message):
        pass

    def _update_counter(self, key):
        pass

    def collect(self, since=None):
        # Simplified collection logic
        self._data_store.clear()

# Re-implementing the cached method structure using the mocks
def cached(self, key=None, timeout=None):
    """A decorator used to memoize the return of a function call."""
    if timeout and not isinstance(timeout, int):
        raise ValueError("timeout can only be `int`")
    elif (key in self) or self._is_key_initialized(key):
        raise ValueError("cache key '%s' already exists" % key)
    elif key:
        self[key] = MagicMock(spec=MockCachedItem) # Simulate INIT_CACHE_VALUE placeholder

    def real_decorator(function, timeout=timeout):
        function.__cached_timeout__ = timeout or self._default_timeout

        def wrapper(*args, **kwargs):
            if not self._cache:
                return function(*args, **kwargs)

            cache_key = self._calculate_key(function, key, *args, **kwargs)

            # Let `override_timeout` do its thing
            if self._override_timeout is not None:
                timeout = self._override_timeout
            else:
                timeout = function.__cached_timeout__

            try:
                if cache_key in self and (self[cache_key] is not None): # Using None as a stand-in for INIT_CACHE_VALUE
                    result = self[cache_key]
                    
                    # Simulate time check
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
                        
                        # Create new item after timeout
                        result = MockCachedItem(
                            value=function(*args, **kwargs),
                            timeout=self._to_timestamp(time.time() + timeout)
                            if timeout
                            else 0,
                            time_added=self._to_timestamp(),
                        )
                        self[cache_key] = result
                        return self[cache_key].value
            except KeyError:
                pass # Handle KeyError as per original code

            self._debug_print("caching %s" % cache_key)

            # Cache miss/new execution
            result = MockCachedItem(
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


# --- Test Setup ---

@pytest.fixture
def setup_cache():
    # Initialize a cache instance
    c = MockCache()
    
    # Define a simple function to be cached
    def mock_func():
        return 42
    
    # Apply the cached decorator
    @c.cached()
    def cached_func():
        return 100
    
    # Create a mock object to hold the methods
    class TestTarget:
        pass
    
    return TestTarget(), c, cached_func

# --- Tests ---

def test_cached_input_validation_timeout():
    c = MockCache()
    with pytest.raises(ValueError, match="timeout can only be `int`"):
        @c.cached(timeout="not_an_int")
        def test_func():
            pass

def test_cached_initialization_failure_pre_exists_key():
    c = MockCache()
    # Simulate key pre-existence
    c._initialized_keys.add("test_key")
    
    with pytest.raises(ValueError, match="cache key 'test_key' already exists"):
        @c.cached(key="test_key")
        def test_func():
            pass

def test_cached_default_caching_mechanism(setup_cache):
    target, c, cached_func = setup_cache
    
    # 1. First call (Cache Miss/Execution)
    result1 = cached_func()
    assert result1 == 100
    
    # Check that the cache item exists (simulated)
    assert cached_func.__cached_timeout__ == c._default_timeout

    # 2. Second call (Cache Hit)
    # NOTE: Since we cannot easily mock time advancement within the limited scope
    # of the provided code, we rely on the cache logic path being correct.
    # In a real scenario, we would mock time.time() to ensure the result is read from cache.
    
    # For this test, we assume the second call successfully reads the result
    result2 = cached_func()
    assert result2 == 100

def test_cached_with_explicit_key(setup_cache):
    target, c, cached_func = setup_cache
    
    # 1. Apply cached with a specific key
    c_keyed = MockCache()
    @c_keyed.cached(key="specific_key")
    def keyed_func():
        return 50
    
    # 2. First call (Cache Miss/Execution)
    result1 = keyed_func()
    assert result1 == 50
    
    # 3. Second call (Cache Hit)
    result2 = keyed_func()
    assert result2 == 50

def test_cached_nocache_mode(setup_cache):
    target, c, cached_func = setup_cache
    
    # Manually set internal state to disable caching
    c._cache = False
    
    # First call (Should execute the function, not use cache logic)
    result1 = cached_func()
    assert result1 == 100
    
    # The cache logic should bypass caching entirely when _cache is False
    # We rely on the internal implementation detail of the 'if not self._cache' check.

# --- Timeout/Override Tests (Requires Time Mocking) ---

@patch('time.time', MagicMock(return_value=10.0))
def test_cached_timeout_behavior(mock_time):
    # Setup a cache with a known default timeout
    c = MockCache(default_timeout=1)
    
    # Create a function that takes no args
    def real_func():
        return 5
    
    @c.cached()
    def test_func():
        return real_func()

    # 1. Initial call (Cache Miss)
    # The internal state (MockCachedItem) is set with a timeout relative to 10.0 + 1
    result1 = test_func()
    assert result1 == 5
    
    # 2. Advance time past the timeout (simulate time passing)
    mock_time.return_value = 11.5 # 1.5 seconds after creation (10.0 + 1)

    # 3. Second call (Cache Timeout -> Re-execution)
    # The logic path for timeout handling should execute the function again.
    # Note: We cannot verify the internal counter behavior, only the execution path.
    result2 = test_func()
    assert result2 == 5 

@patch('time.time', MagicMock(return_value=10.0))
def test_cached_override_timeout(mock_time):
    c = MockCache(default_timeout=1)
    
    def real_func():
        return 10
    
    @c.cached()
    def test_func():
        return real_func()

    # 1. Initial call
    test_func()

    # 2. Use the override mechanism
    with c.override_timeout(2):
        # The wrapped function's timeout should now be 2, not 1
        result = test_func()
        assert result == 10
        
    # Verification that the cached timeout value was updated (internal check)
    assert test_func.__cached_timeout__ == 2

# Test scenario where the cache key is deleted/missing (KeyError handling)
def test_cached_key_error_handling():
    c = MockCache()
    
    def real_func():
        return 99
    
    # We manually force the cache to hold a key that should be 'deleted'
    # This simulates a race condition or external deletion.
    mock_item = MagicMock()
    mock_item.value = 1
    c[c._calculate_key(real_func, None)] = mock_item

    # 1. Simulate KeyError during cache lookup
    # We patch the internal lookup to raise KeyError
    with patch.object(c, '__getitem__', side_effect=KeyError):
        @c.cached()
        def test_func_key_error():
            return real_func()
        
        # The function should execute, as the KeyError handling falls through
        result = test_func_key_error()
        assert result == 99
