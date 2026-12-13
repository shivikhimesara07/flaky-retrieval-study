import pytest
import logging
from unittest.mock import MagicMock, Mock
from fparser.one.parsefortran import FortranParser

# Helper class structure needed for testing the cache mechanism
class MockCacheableParser:
    """A mock class that simulates a fully initialized FortranParser state."""
    def __init__(self, block=None, is_analyzed=False):
        self.block = block
        self.is_analyzed = is_analyzed

def test_fortran_parser_init_not_cached(log):
    """
    Tests the initialization when no cache entry exists for the reader ID.
    """
    # Setup: Create an empty cache
    parser = FortranParser()
    parser.cache = {}

    # Setup: Dummy reader object (must have an id)
    mock_reader = MagicMock()
    mock_reader.id = 'reader_123'

    # Execute
    p = FortranParser(mock_reader)

    # Assertions
    assert p.reader is mock_reader
    assert p.cache is not None
    assert 'reader_123' in p.cache
    
    # Check initial state when not cached
    assert p.block is None
    assert p.is_analyzed is False
    
    # Check logging (should be no info message, only debug level logging)
    assert log.messages['info'] == []
    assert log.messages['debug'] == []

def test_fortran_parser_init_cached_success(log):
    """
    Tests the initialization when a cache entry exists.
    The new parser instance should inherit state from the cached parser.
    """
    # Setup: Create a mock cached parser (the state we want to retrieve)
    mock_cached_parser = MagicMock()
    mock_cached_parser.block = 'some_block_data'
    mock_cached_parser.is_analyzed = True
    
    # Setup: Create the base parser instance that holds the cache
    base_parser = FortranParser()
    base_parser.cache = {}
    
    # Store the mock state in the cache
    reader_id = 'cached_reader'
    base_parser.cache[reader_id] = mock_cached_parser
    
    # Setup: The reader for the new instance
    mock_reader = MagicMock()
    mock_reader.id = reader_id

    # Execute: Initialize the new parser
    p_new = FortranParser(mock_reader)

    # Assertions
    assert p_new.reader is mock_reader
    
    # Check that the cached state was retrieved
    assert p_new.block == 'some_block_data'
    assert p_new.is_analyzed is True
    
    # Check that the new instance is NOT stored in the cache (it was found)
    assert p_new not in base_parser.cache[reader_id]
    
    # Check logging (should log the cache hit)
    assert log.messages['info'] == ['using cached cached_reader']

def test_fortran_parser_init_custom_ignore_comments(log):
    """
    Tests that the ignore_comments parameter is correctly set.
    """
    mock_reader = MagicMock()
    mock_reader.id = 'test'
    
    # Case 1: explicitly False
    p_false = FortranParser(mock_reader, ignore_comments=False)
    assert p_false.ignore_comments is False
    
    # Case 2: explicitly False
    p_false_2 = FortranParser(mock_reader, ignore_comments=False)
    assert p_false_2.ignore_comments is False

    # Case 3: default (True)
    p_true = FortranParser(mock_reader)
    assert p_true.ignore_comments is True
