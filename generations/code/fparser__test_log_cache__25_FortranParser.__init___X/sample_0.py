import pytest
import logging
from unittest.mock import MagicMock, Mock

# Assume FortranParser is available via this import path
from fparser.one.parsefortran import FortranParser 

# Helper class used in the original test to simulate a reader
class Readerlike(object):
    """Dummy reader class with a fixed id."""
    id = 'test_reader'
    
    def next(self):
        """Simple non-failure-causing method."""
        yield 'NOT A THING'
        raise StopIteration

# --- Test Cases ---

def test_init_no_cache_hit_default_comments(log):
    '''
    Tests initialization when the reader ID is new (no cache hit).
    Checks default state (block=None, analyzed=False) and cache update.
    '''
    reader = Readerlike()
    
    # Initialize the parser
    parser = FortranParser(reader)

    # Assertions on initial state
    assert parser.reader is reader
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.ignore_comments is True
    
    # Assertions on caching
    assert reader.id in parser.cache
    assert parser is parser.cache[reader.id]
    
    # Assertions on logging (should be silent)
    assert log.messages == {'debug': [],
                            'info': [],
                            'warning': [],
                            'error': [],
                            'critical': []}

def test_init_cache_hit(log):
    '''
    Tests initialization when the reader ID is already in the cache.
    Checks that cached attributes are correctly loaded and logging occurs.
    '''
    reader = Readerlike()
    
    # 1. Setup a dummy cached parser
    mock_cached_parser = Mock()
    mock_cached_parser.block = "CachedBlock"
    mock_cached_parser.is_analyzed = True
    
    # 2. Manually populate the cache (simulating a prior run)
    # We need to ensure the FortranParser instance has a cache attribute
    parser_instance = FortranParser(reader) 
    parser_instance.cache[reader.id] = mock_cached_parser

    # 3. Run the second initialization
    parser = FortranParser(reader)
    
    # Assertions on attributes loaded from cache
    assert parser.reader is reader
    assert parser.block == "CachedBlock"
    assert parser.is_analyzed is True
    
    # Assertions on caching (the entry should remain the cached object)
    assert parser.cache[reader.id] is mock_cached_parser
    
    # Assertions on logging (should report cache usage)
    expected_log = {'debug': [],
                     'info': ['using cached test_reader'],
                     'warning': [],
                     'error': [],
                     'critical': []}
    assert log.messages == expected_log

def test_init_custom_ignore_comments(log):
    '''
    Tests that the ignore_comments flag is correctly passed and stored.
    '''
    reader = Readerlike()
    
    # Test case 1: ignore comments = False
    parser_no_comments = FortranParser(reader, ignore_comments=False)
    assert parser_no_comments.ignore_comments is False
    
    # Test case 2: ignore comments = True (default)
    parser_with_comments = FortranParser(reader)
    assert parser_with_comments.ignore_comments is True
    
    # Ensure cache logic still works even with custom flags
    # We must use a new reader to avoid interference
    reader2 = Readerlike()
    parser2 = FortranParser(reader2, ignore_comments=False)
    assert parser2.ignore_comments is False
