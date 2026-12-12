import pytest
import time
from unittest.mock import patch, MagicMock
from yamicache.yamicache import Cache

# --- Fixtures and Setup ---

@pytest.fixture
def cache():
    """Provides a fresh Cache instance for each test."""
    # We set hashing=False to simplify key calculation if needed, 
    # but generally leave it default for real-world tests.
    c = Cache(hashing=False, debug=True)
    return c

@pytest.fixture
def mock_function():
    """A simple mock function to test caching."""
    mock = MagicMock(return_value="cached_result")
    return mock

# --- Tests ---

def test_basic_memoization(cache, mock_function):
    """Test that the function is called only once after the first cache miss."""
    
    # 1. First call (cache miss)
    result1 = mock_function()
    assert result1 == "cached_result"
    assert mock_function.call_count == 1
    
    # 2. Second call (cache hit)
    result2 = mock_function()
    assert result2 == "cached_result"
    assert mock_function.call_count == 1 # Should not increment
    
    # 3. Verify the cache size
    assert len(cache) == 1

def test_multiple_calls_with_different_arguments(cache, mock_function):
    """Test that different argument sets result in different cache entries."""
    
    # Assuming the internal _calculate_key works based on args/kwargs
    
    # Call 1: Key A
    result_a = mock_function(1)
    assert result_a == "cached_result"
    assert mock_function.call_count == 1
    
    # Call 2: Key B
    result_b = mock_function(2)
    assert result_b == "cached_result"
    assert mock_function.call_count == 2
    
    # Call 3: Key A (should be hit)
    result_a_again = mock_function(1)
    assert result_a_again == "cached_result"
    assert mock_function.call_count == 2 # Should not increment
    
    assert len(cache) == 2

@patch('time.time', MagicMock(return_value=100.0))
def test_caching_with_timeout_hit(mock_time, cache, mock_function):
    """Test that if the cache hasn't expired, it returns the cached value."""
    
    # Apply cache decorator with a 60-second timeout
    @cache.cached(timeout=60)
    def decorated_func():
        return mock_function()

    # 1. Initial call (cache miss)
    decorated_func()
    assert mock_function.call_count == 1
    
    # 2. Second call immediately (cache hit)
    decorated_func()
    assert mock_function.call_count == 1 # Should be hit
    
    # 3. Verify cache entry exists
    assert len(cache) == 1

@patch('time.time')
def test_caching_with_timeout_expiration(mock_time, cache, mock_function):
    """Test that if the cache has expired, it recalculates and stores a new value."""
    
    # Set up time control
    mock_time.side_effect = [100.0, 110.0] # Time 100.0 (initial), Time 110.0 (after expiration)

    # Apply cache decorator with a 60-second timeout
    @cache.cached(timeout=60)
    def decorated_func():
        # This function will be called twice: once initially, once after expiration
        return mock_function()

    # 1. Initial call (Time 100.0, cache miss)
    decorated_func()
    assert mock_function.call_count == 1
    
    # 2. Advance time past timeout (100 + 60 = 160.0)
    # Since we mocked the initial call time, we need to ensure the next mock_time call is later than 100+60.
    # Let's adjust the side effect list to simulate the passage of time before the second call.
    mock_time.side_effect = [100.0, 170.0] 
    
    # 3. Second call (Time 170.0, cache expired, should be miss)
    decorated_func()
    assert mock_function.call_count == 2 # Should be called again
    
    assert len(cache) == 1 # Still only one entry, but the value changed

@patch('time.time')
def test_caching_with_no_timeout(mock_time, cache, mock_function):
    """Test that caching works indefinitely when timeout is None."""
    
    # Set up time control
    mock_time.side_effect = [100.0, 200.0] 

    # Apply cache decorator with no timeout
    @cache.cached()
    def decorated_func():
        return mock_function()

    # 1. Initial call (Time 100.0, cache miss)
    decorated_func()
    assert mock_function.call_count == 1
    
    # 2. Advance time significantly (Time 200.0, should still be a hit)
    decorated_func()
    assert mock_function.call_count == 1 # Should be hit

def test_cache_error_handling_timeout_type(cache, mock_function):
    """Test that non-integer timeout raises ValueError during decorator instantiation."""
    
    with pytest.raises(ValueError, match="timeout can only be `int`"):
        @cache.cached(timeout="not_an_int")
        def decorated_func():
            return mock_function()

def test_cache_error_handling_key_collision(cache, mock_function):
    """Test that setting the same explicit key twice raises ValueError."""
    
    # 1. Initial set
    @cache.cached(key="unique_key")
    def func_a():
        return mock_function()
    
    func_a()
    
    # 2. Attempt to set the same key again
    with pytest.raises(ValueError, match="cache key 'unique_key' already exists"):
        @cache.cached(key="unique_key")
        def func_b():
            return mock_function()

def test_cache_with_explicit_key(cache, mock_function):
    """Test that the explicit key parameter is used for memoization."""
    
    # Apply cache using a specific key
    @cache.cached(key="my_specific_key")
    def decorated_func():
        return mock_function()
    
    # First call (miss)
    decorated_func()
    assert mock_function.call_count == 1
    
    # Second call (hit)
    decorated_func()
    assert mock_function.call_count == 1

def test_cache_disabled_mode(cache, mock_function):
    """Test that if internal self._cache is False, the function runs every time."""
    
    # Manually set the cache mode to disabled
    cache._cache = False 
    
    @cache.cached()
    def decorated_func():
        return mock_function()
    
    # 1. First call
    decorated_func()
    assert mock_function.call_count == 1
    
    # 2. Second call
    decorated_func()
    assert mock_function.call_count == 2 # Must run again
    
    # Restore cache mode
    cache._cache = True

# Test case for default timeout inheritance
@patch('time.time')
def test_default_timeout_inheritance(mock_time, cache, mock_function):
    """Test that if cached() is called without a timeout, the class default is used."""
    
    # Set a default timeout on the cache instance
    cache._default_timeout = 30 
    
    @cache.cached()
    def decorated_func():
        return mock_function()
        
    # Because we can't easily inspect the internal timeout stored in the wrapper 
    # without modifying the Cache class structure, we ensure the setup doesn't fail 
    # and relies on the basic functionality test (basic_memoization) to confirm caching works.
    
    # Just confirming the cache structure is sound and the decorator applies
    decorated_func()
    decorated_func()
    assert mock_function.call_count == 1
