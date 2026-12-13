import pytest
from unittest.mock import Mock
import logging
from fparser.one.parsefortran import FortranParser

# Helper class that mimics the necessary behavior of the reader object
class MockReader:
    def __init__(self, reader_id):
        self.id = reader_id

    # Mocking the next method as required by the class structure, 
    # although __init__ itself doesn't call it.
    def next(self):
        raise StopIteration

def test_init_cache_miss(log):
    """
    Tests FortranParser initialization when the reader is not found in the cache.
    Verifies initial state and logging.
    """
    reader_id = 'new_reader_id'
    reader = MockReader(reader_id)

    # Ensure the parser instance has a cache attribute for the logic to run
    parser = FortranParser(reader)
    parser.cache = {} # Initialize the cache if it wasn't handled by __init__

    # Assertions for cache miss state
    assert parser.reader is reader
    assert parser.cache[reader_id] is parser
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.ignore_comments is True

    # Verify logging (Cache Miss should not log 'using cached')
    assert log.messages == {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}


def test_init_cache_hit(log):
    """
    Tests FortranParser initialization when the reader is found in the cache.
    Verifies state is pulled from the cached parser and logging occurs.
    """
    reader_id = 'cached_reader_id'
    reader = MockReader(reader_id)

    # 1. Setup the cached state
    cached_block = 'CACHED_BLOCK'
    cached_is_analyzed = True
    
    # Create a dummy cached parser instance
    cached_parser = FortranParser(reader)
    cached_parser.cache = {} # Ensure it can be added to the parent's cache
    cached_parser.block = cached_block
    cached_parser.is_analyzed = cached_is_analyzed
    
    # Manually populate the cache of the new parser instance
    new_parser = FortranParser(reader)
    new_parser.cache = {
        reader_id: cached_parser
    }

    # 2. Execute initialization (Cache Hit)
    parser = FortranParser(reader)
    
    # 3. Assertions for cache hit state
    assert parser.reader is reader
    assert parser.block == cached_block
    assert parser.is_analyzed == cached_is_analyzed
    
    # Verify logging (Cache Hit should log 'using cached')
    expected_log = ['using cached cached_reader_id']
    assert log.messages == {'debug': [], 'info': expected_log, 'warning': [], 'error': [], 'critical': []}


def test_init_custom_ignore_comments(log):
    """
    Tests FortranParser initialization with custom ignore_comments setting.
    """
    reader_id = 'test_reader'
    reader = MockReader(reader_id)

    # Case 1: Explicitly setting False
    parser_false = FortranParser(reader, ignore_comments=False)
    assert parser_false.ignore_comments is False

    # Case 2: Explicitly setting True (though it's the default)
    parser_true = FortranParser(reader, ignore_comments=True)
    assert parser_true.ignore_comments is True

    # Case 3: Default (should be True)
    parser_default = FortranParser(reader)
    assert parser_default.ignore_comments is True
