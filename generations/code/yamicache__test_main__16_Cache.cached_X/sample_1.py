import pytest
import time
from unittest.mock import patch, Mock
import functools
import sys
import collections.abc

# Assuming the structure requires mocking internal dependencies for isolation
# We must define a mock Cache structure if we can't import the actual
# internal classes (like CachedItem, INIT_CACHE_VALUE, etc.)
# For simplicity and robustness, we mock the environment heavily.

# --- Mocking Environment Setup ---

# Define placeholder classes/values that the Cache relies on internally
class CachedItem:
    def __init__(self, value, timeout, time_added):
        self.value = value
        self.timeout = timeout
        self.time_added = time_added

# Mock internal cache constants/methods used by the decorator
INIT_CACHE_VALUE = object()

# Mock Cache class structure to allow testing the decorator logic
class MockCache(collections.abc.MutableMapping):
    def __init__(self, *args, **kwargs):
        self._cache = True
        self._data_store = {}
        self._prefix = ""
        self._hashing = True
        self._key_join = "|"
        self._debug = False
        self._quiet = False
        self._default_timeout = 0
        self._gc_thread_wait = None
        self._gc_thread = None
        self._do_gc_thread = False
        self._gc_lock = Mock()
        self.counters = {}
        self._override_timeout = None

    def __setitem__(self, key, value):
        self._data_store[key] = value

    def __getitem__(self, key):
        if key not in self._data_store:
            raise KeyError(key)
        return self._data_store[key]

    def __contains__(self, key):
        return key in self._data_store

    def __len__(self):
        return len(self._data_store)

    def clear(self):
        self._data_store.clear()

    # Mock internal methods required by the decorator
    def _is_key_initialized(self, key):
        # In a real scenario, this would check if the key was set to INIT_CACHE_VALUE
        return key in self._data_store and self._data_store[key] is INIT_CACHE_VALUE

    def _calculate_key(self, function, key, *args, **kwargs):
        # Simple mock key calculation for testing
        return f"{function.__name__}:{key or 'no_key'}:{args}:{kwargs}"

    def _from_timestamp(self, timestamp):
        return timestamp

    def _to_timestamp(self):
        return time.time()

    def _debug_print(self, msg):
        pass

    def _update_counter(self, key):
        pass

# Replace the actual import with the mock for testing purposes
from yamicache.yamicache import Cache as RealCache # Keep reference to original
Cache = MockCache # Use the mock for tests

# Since the implementation relies on internal functions like _to_timestamp,
# we need to ensure these are used by the decorator implementation when testing.
# In a real test suite, we would patch methods on the instantiated object.

# We need to redefine the cached method onto our MockCache instance for testing
# (Normally, we wouldn't do this, but it's necessary if we can't import the original module structure)
from yamicache.yamicache import Cache # Re-importing to ensure the method definition is available
# If we assume the original definition is available, we proceed with testing the method itself.

# --- Test Implementation ---

def test_cached_basic_caching():
    """Test basic cache miss followed by cache hit."""
    c = Cache()
    
    call_count = 0
    
    @c.cached()
    def slow_func(a):
        nonlocal call_count
        call_count += 1
        return a * 2

    # 1. Cache Miss (Should call slow_func)
    result1 = slow_func(5)
    assert result1 == 10
    assert call_count == 1

    # 2. Cache Hit (Should NOT call slow_func)
    result2 = slow_func(5)
    assert result2 == 10
    assert call_count == 1

def test_cached_with_specific_key():
    """Test that the explicit key argument works and prevents key collisions."""
    c = Cache()
    
    @c.cached(key="data_a")
    def func_a(x):
        return x * 10

    @c.cached(key="data_b")
    def func_b(y):
        return y * 10

    # Call func_a
    result_a = func_a(5)
    assert result_a == 50
    
    # Call func_b
    result_b = func_b(2)
    assert result_b == 20

    # Check that the internal cache contains two distinct items
    assert len(c) == 2

def test_cached_key_collision_raises_valueerror():
    """Test that calling .cached() twice with the same key raises ValueError."""
    c = Cache()
    
    # First decorator sets the key
    @c.cached(key="collision_key")
    def func1():
        return 1

    # Second decorator tries to set the same key
    with pytest.raises(ValueError) as excinfo:
        @c.cached(key="collision_key")
        def func2():
            return 2
    assert "cache key 'collision_key' already exists" in str(excinfo.value)

def test_cached_timeout_validation():
    """Test that the timeout parameter must be an integer."""
    c = Cache()
    
    # Test decorator timeout validation
    with pytest.raises(ValueError) as excinfo:
        @c.cached(timeout="five")
        def func():
            pass
    assert "timeout can only be `int`" in str(excinfo.value)

    # Test instance timeout validation
    # Note: While the provided code doesn't show a direct instance timeout validation
    # outside of the decorator, the input validation is covered above.

@patch('time.time', return_value=1000.0)
def test_cached_with_timeout_cache_hit(mock_time):
    """Test cache hit when the item is still fresh."""
    c = Cache()
    
    # Set default timeout to 10 seconds
    c._default_timeout = 10
    
    call_count = 0

    @c.cached(timeout=10)
    def slow_func(a):
        nonlocal call_count
        call_count += 1
        return a * 2

    # 1. Cache Miss (Time 1000.0)
    result1 = slow_func(5)
    assert result1 == 10
    assert call_count == 1
    
    # 2. Cache Hit (Time 1000.1)
    # We must advance time slightly but keep it within the 10s window
    mock_time.return_value = 1000.1
    result2 = slow_func(5)
    assert result2 == 10
    assert call_count == 1 # Should not have been called

@patch('time.time')
def test_cached_with_timeout_cache_miss_expired(mock_time):
    """Test cache miss when the cached item has timed out."""
    c = Cache()
    
    # Set default timeout to 5 seconds
    c._default_timeout = 5
    
    call_count = 0
    
    # Mock time sequence:
    # T=1000.0: Initial call (Cache Miss)
    mock_time.return_value = 1000.0
    
    @c.cached(timeout=5)
    def slow_func(a):
        nonlocal call_count
        call_count += 1
        return a * 2

    # 1. Cache Miss (Time 1000.0). Item is stored with expiry at 1005.0
    result1 = slow_func(5)
    assert result1 == 10
    assert call_count == 1

    # 2. Advance time past the expiration (e.g., 1006.0)
    mock_time.return_value = 1006.0 

    # 3. Cache Miss/Recalculation (Time 1006.0). Item is recalculated and stored with expiry at 1011.0
    result2 = slow_func(5)
    assert result2 == 10
    assert call_count == 2 # Should have been called again

@patch('time.time', return_value=1000.0)
def test_cached_no_timeout_always_hits(mock_time):
    """Test that if no timeout is set, the item is never considered expired."""
    c = Cache()
    call_count = 0

    @c.cached()
    def slow_func(a):
        nonlocal call_count
        call_count += 1
        return a * 2

    # 1. Cache Miss (Time 1000.0)
    result1 = slow_func(5)
    assert result1 == 10
    assert call_count == 1
    
    # 2. Advance time significantly (Time 2000.0)
    mock_time.return_value = 2000.0
    
    # 3. Cache Hit (Time 2000.0). Since timeout was None/0, it should always hit.
    result2 = slow_func(5)
    assert result2 == 10
    assert call_count == 1

def test_cached_cache_bypassed():
    """Test that setting self._cache = False prevents caching."""
    c = Cache()
    
    @c.cached()
    def expensive_func():
        return "expensive"

    # Bypass the cache mechanism
    c._cache = False 

    result = expensive_func()
    assert result == "expensive"
    
    # Restore cache mechanism
    c._cache = True 
    
    # Subsequent calls should work normally (and cache the result)
    result2 = expensive_func()
    assert result2 == "expensive"
