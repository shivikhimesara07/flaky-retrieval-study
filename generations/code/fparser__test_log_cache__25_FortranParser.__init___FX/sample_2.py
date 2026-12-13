import pytest
import fparser.one.parsefortran
from fparser.one.parsefortran import FortranParser

# Utility class mimicking the reader structure
class MockReader:
    def __init__(self, reader_id):
        self.id = reader_id
    
    def next(self):
        # Minimal required implementation for a reader-like object
        yield "test_data"
        raise StopIteration

# Note: To properly test the cache functionality as designed in the source,
# we must ensure the FortranParser class has a cache attribute that persists.
# We will rely on the structure inherent in the project's environment.

def test_init_cache_miss(log):
    '''
    Tests initialization when the reader is not in the cache (Cache Miss).
    
    Should initialize attributes, cache the instance, and log nothing related to caching.
    '''
    reader = MockReader('new_reader')
    
    log.reset()
    parser = FortranParser(reader)
    
    # Assert initial state for a cache miss
    assert parser.reader is reader
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.ignore_comments is True
    
    # Ensure it was cached (the cache size should be 1)
    assert len(parser.cache) == 1
    assert parser.reader.id in parser.cache
    
    # Check logging output
    assert log.messages == {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}

def test_init_cache_hit(log):
    '''
    Tests initialization when the reader is already in the cache (Cache Hit).
    
    Should retrieve attributes from the cached parser and log a cache hit message.
    '''
    reader = MockReader('cached_reader')
    
    # 1. Setup: Create and cache a dummy parser instance first
    parser_original = FortranParser(reader)
    parser_original.block = "some_block_data"
    parser_original.is_analyzed = True
    
    # 2. Test: Create a second parser instance using the same reader (Cache Hit)
    log.reset()
    parser_cached = FortranParser(reader)
    
    # Assert attributes were retrieved from the cache
    assert parser_cached.reader is reader
    assert parser_cached.block == "some_block_data"
    assert parser_cached.is_analyzed is True
    
    # Ensure the instance is still registered in the cache (it shouldn't overwrite, 
    # but the cache dictionary structure is maintained)
    assert len(parser_cached.cache) == 1
    
    # Check logging output
    assert log.messages == {'debug': [], 'info': ['using cached cached_reader'], 'warning': [], 'error': [], 'critical': []}

def test_init_ignore_comments_false(log):
    '''
    Tests initialization with ignore_comments=False.
    '''
    reader = MockReader('ignore_test')
    
    log.reset()
    parser = FortranParser(reader, ignore_comments=False)
    
    assert parser.ignore_comments is False
    # Since this is a cache miss, it should have cached the instance
    assert len(parser.cache) == 1
    
def test_init_ignore_comments_true_default(log):
    '''
    Tests initialization using the default ignore_comments=True.
    '''
    reader = MockReader('default_test')
    
    log.reset()
    parser = FortranParser(reader)
    
    assert parser.ignore_comments is True
    # Since this is a cache miss, it should have cached the instance
    assert len(parser.cache) == 1
