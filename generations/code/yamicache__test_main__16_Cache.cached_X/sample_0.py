from __future__ import print_function
import time
import pytest
from unittest.mock import MagicMock, patch

# Assuming the necessary internal structures are available or mockable
# In a real environment, we would import these from yamicache.yamicache
class CachedItem:
    """Mock representation of the cached item structure."""
    def __init__(self, value, timeout, time_added):
        self.value = value
        self.timeout = timeout
        self.time_added = time_added

# Sentinel value used internally by Cache
INIT_CACHE_VALUE = object()

# Mock the Cache class structure needed for testing cached()
class MockCache:
    def __init__(self, hashing=True, key_join="|", debug=False, prefix=None, quiet=False, default_timeout=0, gc_thread_wait=None):
        self._prefix = prefix or ""
        self._hashing = hashing
        self._key_join = key_join
        self._debug = debug
        self._quiet = quiet
        self._cache = True
        self._data_store = {}
        self._default_timeout = default_timeout
        self._gc_thread_wait = gc_thread_wait
        self._gc_thread = None
        self._do_gc_thread = False
        self._gc_lock = MagicMock()
        self.counters = {}
        self._override_timeout = None

    def __setitem__(self, key, value):
        self._data_store[key] = value

    def __getitem__(self, key):
        return self._data_store[key]

    def __contains__(self, key):
        return key in self._data_store

    def clear(self):
        self._data_store.clear()

    # Mock internal methods used by the original code
    def _is_key_initialized(self, key):
        # Mocked implementation: assume check is simple for tests
        return key in self._data_store and self._data_store[key] is INIT_CACHE_VALUE

    def _calculate_key(self, function, key, *args, **kwargs):
        # Simple key calculation for testing
        return str(key) if key is not None else hash(function)

    def _to_timestamp(self):
        return time.time()

    def _from_timestamp(self, ts):
        return ts

    def _debug_print(self, msg):
        pass

    def _update_counter(self, key):
        pass

    def cached(self, key=None, timeout=None):
        # Replicating the actual cached method logic here for testing
        if timeout and not isinstance(timeout, int):
            raise ValueError("timeout can only be `int`")
        elif (key in self) or self._is_key_initialized(key):
            raise ValueError("cache key '%s' already exists" % key)
        elif key:
            self[key] = INIT_CACHE_VALUE

        def real_decorator(function, timeout=timeout):
            function.__cached_timeout__ = timeout or self._default_timeout

            @patch.object(time, 'time')
            def wrapper(*args, **kwargs):
                current_time = time.time()

                if not self._cache:
                    return function(*args, **kwargs)

                cache_key = self._calculate_key(function, key, *args, **kwargs)

                if self._override_timeout is not None:
                    t = self._override_timeout
                else:
                    t = function.__cached_timeout__

                try:
                    if cache_key in self and (self[cache_key] is not INIT_CACHE_VALUE):
                        result = self[cache_key]
                        if (not result.timeout) or (
                            result.timeout
                            and (current_time <= self._from_timestamp(result.timeout))
                        ):
                            self._debug_print("cache hit : %s" % cache_key)
                            self._update_counter(cache_key)
                            return result.value
                        elif result.timeout and (
                            current_time > self._from_timestamp(result.timeout)
                        ):
                            self._debug_print("cache timeout: %s" % cache_key)
                            # Recalculate
                            new_timeout = self._to_timestamp(current_time + t) if t else 0
                            result = CachedItem(
                                value=function(*args, **kwargs),
                                timeout=new_timeout,
                                time_added=self._to_timestamp(),
                            )
                            self[cache_key] = result
                            return self[cache_key].value
                except KeyError:
                    self._debug_print("KeyError %s" % cache_key)

                self._debug_print("caching %s" % cache_key)

                result = CachedItem(
                    value=function(*args, **kwargs),
                    timeout=self._to_timestamp(current_time + t) if t else None,
                    time_added=self._to_timestamp(),
                )
                self[cache_key] = result
                return result.value

            return wrapper

        return real_decorator

# We will use the MockCache class as the substitute for Cache
Cache = MockCache


@pytest.fixture
def cache():
    """Fixture for a fresh Cache instance for each test."""
    return Cache(default_timeout=10)

@pytest.fixture
def mock_time(mocker):
    """Fixture to control time.time()."""
    return mocker.patch('time.time', return_value=100.0)

def test_cached_validation_errors(cache):
    # Test invalid timeout in cached() call
    with pytest.raises(ValueError, match="timeout can only be `int`"):
        cache.cached(timeout="five")

    # Test key collision when key is provided
    cache.cached(key="test_key")
    with pytest.raises(ValueError, match="cache key 'test_key' already exists"):
        cache.cached(key="test_key")

    # Test collision when internal key check is triggered (mocked)
    cache._data_store["internal_key"] = INIT_CACHE_VALUE
    with pytest.raises(ValueError, match="cache key 'internal_key' already exists"):
        cache.cached(key="internal_key")

def test_cache_miss_and_store(cache, mock_time):
    """Tests the initial call (cache miss) and subsequent storage."""
    
    # Define a function that tracks calls
    call_count = 0
    def func():
        nonlocal call_count
        call_count += 1
        return 42
    
    @cache.cached()
    def decorated_func():
        return func()

    # 1. First call (Cache Miss)
    result1 = decorated_func()
    assert result1 == 42
    assert call_count == 1
    assert len(cache._data_store) == 1
    
    # Check the stored item is a CachedItem (and not INIT_CACHE_VALUE)
    stored_item = cache._data_store[cache._calculate_key(decorated_func, None)]
    assert stored_item is not INIT_CACHE_VALUE
    
    # 2. Second call (Cache Hit)
    mock_time.return_value = 101.0 # Time advances, but still within timeout (10s)
    result2 = decorated_func()
    assert result2 == 42
    assert call_count == 1 # Function should not run again

def test_cache_hit_with_custom_timeout(cache, mock_time):
    """Tests cache hit when a custom timeout is provided."""
    
    call_count = 0
    def func():
        nonlocal call_count
        call_count += 1
        return "data"
    
    # Use a specific cache instance for the test
    c = cache
    
    # 1. Cache Miss (Timeout = 5s)
    @c.cached(timeout=5)
    def decorated_func():
        return func()

    mock_time.return_value = 100.0
    result1 = decorated_func()
    assert result1 == "data"
    assert call_count == 1

    # 2. Cache Hit (Time 101.0, still valid)
    mock_time.return_value = 101.0
    result2 = decorated_func()
    assert result2 == "data"
    assert call_count == 1 # No recalculation

def test_cache_expiration_and_recalculation(cache, mock_time):
    """Tests that expired items trigger recalculation and update the timeout."""
    
    call_count = 0
    def func():
        nonlocal call_count
        call_count += 1
        return "fresh_data"
    
    # 1. Cache Miss (Timeout = 5s)
    @cache.cached(timeout=5)
    def decorated_func():
        return func()

    # Time 100.0: Initial call
    mock_time.return_value = 100.0
    result1 = decorated_func()
    assert result1 == "fresh_data"
    assert call_count == 1
    
    # Time 105.1: Time has passed the 5s timeout (100 + 5 = 105)
    mock_time.return_value = 105.1
    
    # 2. Cache Expired: Should run function again (recalculation)
    result2 = decorated_func()
    assert result2 == "fresh_data"
    assert call_count == 2 # Function ran again
    
    # Check the stored item was updated with a new timeout (105.1 + 5 = 110.1)
    stored_item = cache._data_store[cache._calculate_key(decorated_func, None)]
    assert stored_item.timeout == pytest.approx(110.1)

def test_cache_bypass_when_not_cached(cache, mock_time):
    """Tests behavior when the cache is explicitly disabled."""
    
    call_count = 0
    def func():
        nonlocal call_count
        call_count += 1
        return "un-cached"
    
    c = cache
    c._cache = False # Disable caching

    @c.cached()
    def decorated_func():
        return func()

    # First call (Cache bypass)
    mock_time.return_value = 100.0
    result1 = decorated_func()
    assert result1 == "un-cached"
    assert call_count == 1
    
    # Second call (Cache bypass)
    mock_time.return_value = 105.0
    result2 = decorated_func()
    assert result2 == "un-cached"
    assert call_count == 2 # Function runs every time

def test_key_argument_handling(cache, mock_time):
    """Tests that the key parameter is used correctly."""
    
    call_count = 0
    def func():
        nonlocal call_count
        call_count += 1
        return "data"
    
    # Test with a specific key
    key_name = "user_data_123"
    
    @cache.cached(key=key_name)
    def decorated_func():
        return func()

    # Miss
    mock_time.return_value = 100.0
    result1 = decorated_func()
    assert result1 == "data"
    assert call_count == 1
    
    # Hit
    mock_time.return_value = 101.0
    result2 = decorated_func()
    assert result2 == "data"
    assert call_count == 1

    # Test uncached call (key=None)
    @cache.cached()
    def undecorated_func():
        return 99
    
    # Miss (using function hash as key)
    mock_time.return_value = 102.0
    result3 = undecorated_func()
    assert result3 == 99
    assert call_count == 2 # Function ran for the undecorated call
    assert len(cache._data_store) == 2 # One entry for key_name, one for undecorated_func

def test_default_timeout_usage(cache, mock_time):
    """Tests when cached() is called without an explicit timeout."""
    
    # Setup cache with default_timeout=5
    c = Cache(default_timeout=5)
    call_count = 0
    
    @c.cached()
    def decorated_func():
        nonlocal call_count
        call_count += 1
        return "data"

    # 1. Miss (Initial call, uses default timeout 5s)
    mock_time.return_value = 100.0
    result1 = decorated_func()
    assert result1 == "data"
    assert call_count == 1
    
    stored_item = c._data_store[c._calculate_key(decorated_func, None)]
    assert stored_item.timeout == pytest.approx(105.0)

    # 2. Hit (Still valid)
    mock_time.return_value = 101.0
    result2 = decorated_func()
    assert result2 == "data"
    assert call_count == 1

    # 3. Expiration (Time > 105.0)
    mock_time.return_value = 106.0
    result3 = decorated_func()
    assert result3 == "data"
    assert call_count == 2 # Recalculation occurred
    
    # Check new timeout (106 + 5 = 111)
    stored_item_new = c._data_store[c._calculate_key(decorated_func, None)]
    assert stored_item_new.timeout == pytest.approx(111.0)
