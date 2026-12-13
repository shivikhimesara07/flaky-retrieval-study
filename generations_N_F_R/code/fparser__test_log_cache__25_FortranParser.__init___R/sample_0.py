import pytest
import logging
from unittest.mock import MagicMock, Mock

# Import the class under test
from fparser.one.parsefortran import FortranParser

def create_mock_reader(reader_id):
    """Creates a simple mock reader object."""
    mock_reader = Mock()
    mock_reader.id = reader_id
    return mock_reader

def setup_parser_with_cache_hit(parser_instance, reader):
    """
    Pre-populates the cache so that the next call to __init__ results in a cache hit.
    """
    # Create a mock object that will be "cached"
    cached_parser = Mock(spec=FortranParser)
    cached_parser.block = "pre-existing_block"
    cached_parser.is_analyzed = True
    
    # Manually set the state on the current parser instance's cache
    parser_instance.cache[reader.id] = cached_parser

def test_init_cache_miss_initial_state(log):
    '''
    Tests the initialization when the reader ID is not in the cache.
    '''
    # 1. Setup: Ensure the cache is empty
    parser = FortranParser()
    
    # 2. Test execution
    mock_reader = create_mock_reader('test_id')
    
    # Create a new parser instance (cache miss)
    new_parser = FortranParser(mock_reader)

    # 3. Assertions
    # Check state initialization (Cache Miss path)
    assert new_parser.block is None
    assert new_parser.is_analyzed is False
    # Check cache population
    assert 'test_id' in new_parser.cache
    assert new_parser.cache['test_id'] is new_parser
    # Check logging (should be no info logs)
    assert log.messages['info'] == []

def test_init_cache_hit_state_update(log):
    '''
    Tests the initialization when the reader ID is found in the cache.
    '''
    mock_reader = create_mock_reader('cached_id')
    
    # 1. Setup: Create a dummy parser and manually prime the cache
    parser_base = FortranParser()
    setup_parser_with_cache_hit(parser_base, mock_reader)

    # 2. Test execution (Cache Hit)
    new_parser = FortranParser(mock_reader)

    # 3. Assertions
    # Check that the state was pulled from the cached object
    assert new_parser.is_analyzed is True
    assert new_parser.block == "pre-existing_block"
    # Check logging (should log the cache hit)
    assert log.messages['info'] == ['using cached cached_id']

def test_init_ignore_comments_param(log):
    '''
    Tests that the ignore_comments parameter is correctly assigned.
    '''
    mock_reader = create_mock_reader('any_id')

    # Case 1: ignore_comments = True (default behavior)
    parser_true = FortranParser(mock_reader)
    assert parser_true.ignore_comments is True
    
    # Case 2: ignore_comments = False
    parser_false = FortranParser(mock_reader, ignore_comments=False)
    assert parser_false.ignore_comments is False

def test_init_cache_interaction_and_state_integrity(log):
    '''
    Tests that the cache logic behaves consistently, especially when subsequent 
    calls are made.
    '''
    mock_reader = create_mock_reader('integrity_test')
    
    # 1. First call (Cache Miss)
    parser1 = FortranParser(mock_reader)
    assert parser1.is_analyzed is False
    assert parser1.block is None
    
    # 2. Second call (Cache Hit)
    # We need a mock object to be in the cache for the second call to work
    mock_cached_object = MagicMock()
    mock_cached_object.is_analyzed = True
    mock_cached_object.block = 'cached_data'
    
    # Manually set the cache state for the second parser instance
    parser2 = FortranParser()
    parser2.cache[mock_reader.id] = mock_cached_object
    
    # Now, check the state of parser2 (Cache Hit)
    assert parser2.is_analyzed is True
    assert parser2.block == 'cached_data'
    
    # Verify that parser1 and parser2 are different instances
    assert parser1 is not parser2
