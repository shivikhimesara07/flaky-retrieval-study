import pytest
import logging
from fparser.one.parsefortran import FortranParser

# Helper class to simulate a reader object
class DummyReader:
    def __init__(self, reader_id):
        self.id = reader_id
    
    def next(self):
        # Dummy implementation for completeness, though not strictly needed for __init__ tests
        raise StopIteration

@pytest.fixture
def fresh_parser_instance():
    """
    Fixture to ensure a clean FortranParser instance for each test.
    We must explicitly reset the cache if we want to reliably test cache misses/hits.
    """
    # Create an instance that has an empty cache state
    parser = FortranParser(DummyReader('test_id'))
    parser.cache.clear()
    return parser

def test_init_no_cache_hit(fresh_parser_instance, log):
    """
    Tests initialization when the reader ID is not in the cache.
    Should set block=None, is_analyzed=False, cache the instance, and log appropriately.
    """
    # Ensure cache is empty before calling init
    fresh_parser_instance.cache.clear()
    
    # Reset logs
    log.reset()

    # Re-initialize the parser with the same reader (simulating initial call)
    # We use the existing instance but reset its internal state for this test
    parser = FortranParser(fresh_parser_instance.reader)

    # Assertions
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.ignore_comments is True # Default
    assert parser.reader.id in parser.cache
    assert parser == parser.cache[parser.reader.id] # Check that the instance itself is cached

    # Check logging: DEBUG level set (implicit), INFO log for cache miss (should not happen here, but we check for state changes)
    # Since the logic is: if reader.id in self.cache: use cache; else: cache self.
    # A cache miss should log nothing (or only the initial DEBUG setting).
    # We check that the 'using cached' message is NOT present.
    assert 'using cached' not in log.messages['info']


def test_init_cache_hit(fresh_parser_instance, log):
    """
    Tests initialization when the reader ID is already in the cache.
    Should retrieve cached state, log 'using cached', and not overwrite properties.
    """
    reader_id = 'cached_data'
    
    # 1. Simulate an existing entry in the cache
    cached_parser = FortranParser(DummyReader(reader_id))
    cached_parser.block = "CachedBlock"
    cached_parser.is_analyzed = True
    cached_parser.cache[reader_id] = cached_parser
    cached_parser.cache.clear() # Clear transient cache state

    # 2. Initialize a new parser instance pointing to the cached reader
    parser = FortranParser(DummyReader(reader_id))

    # Assertions on state retrieval
    assert parser.block == "CachedBlock"
    assert parser.is_analyzed is True
    assert parser.ignore_comments is True # The new instance still sets its own ignore_comments

    # Assertions on caching mechanism
    # Note: In the provided code, the cache stores the parser instance itself.
    # When a hit occurs, the newly initialized parser instance doesn't modify the cache, 
    # but rather uses the properties of the cached parser object.
    # Since the logic `if reader.id in self.cache:` happens before `self.cache[reader.id] = self`, 
    # the cache entry remains the original object.
    assert parser.reader.id in parser.cache
    assert parser.cache[reader_id] is cached_parser

    # Check logging: INFO log for cache hit
    assert log.messages['info'] == ['using cached cached_data']


def test_init_ignore_comments_setting(fresh_parser_instance, log):
    """
    Tests that the ignore_comments parameter is correctly applied.
    """
    # Test default (True)
    parser_default = FortranParser(fresh_parser_instance.reader)
    assert parser_default.ignore_comments is True
    
    # Test explicit False
    parser_no_comments = FortranParser(fresh_parser_instance.reader, ignore_comments=False)
    assert parser_no_comments.ignore_comments is False
