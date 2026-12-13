import pytest
import logging
from typing import Any

# Import the class under test
from fparser.one.parsefortran import FortranParser

# Helper class mimicking the behavior of a reader object
class DummyReader:
    def __init__(self, reader_id):
        self.id = reader_id

# Helper class mimicking a previously cached FortranParser instance
class MockCachedParser:
    def __init__(self, block_value, analyzed_value):
        self.block = block_value
        self.is_analyzed = analyzed_value


@pytest.fixture
def mock_reader_a():
    return DummyReader('reader_a')

@pytest.fixture
def mock_reader_b():
    return DummyReader('reader_b')


def test_init_no_cache_hit(mock_reader_a, log):
    """
    Tests initialization when the reader ID is not found in the cache.
    """
    parser = FortranParser()
    
    # Ensure the cache is empty before the call (although default setup should handle this)
    parser.cache = {} 

    # Initialize
    parser.reader = mock_reader_a
    
    # Assertions based on the 'else' block in __init__
    assert parser.cache is not None
    assert 'reader_a' in parser.cache
    assert parser is parser.cache['reader_a']
    
    # Check default state
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.ignore_comments is True # Default value

    # Check logging: Should NOT log a cache hit
    expected_messages = {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}
    assert log.messages == expected_messages


def test_init_cache_hit(mock_reader_a, log):
    """
    Tests initialization when the reader ID is found in the cache.
    """
    # 1. Pre-populate the cache with a mock object
    cached_block = "pre_analyzed_block"
    cached_is_analyzed = True
    
    mock_cached_parser = MockCachedParser(cached_block, cached_is_analyzed)
    
    # We need a base parser instance to hold the cache
    base_parser = FortranParser()
    base_parser.cache = {}
    base_parser.cache['reader_a'] = mock_cached_parser

    # 2. Run the initialization for the new instance
    parser = FortranParser()
    parser.reader = mock_reader_a
    
    # Assertions based on the 'if' block in __init__
    
    # Check that the new instance inherited the properties from the cached object
    assert parser.block == cached_block
    assert parser.is_analyzed == cached_is_analyzed
    
    # Check that the new instance is NOT the same object as the cached one
    assert parser is not mock_cached_parser
    
    # Check logging: Should log a cache hit
    expected_messages = {'debug': [], 'info': ['using cached reader_a'], 'warning': [], 'error': [], 'critical': []}
    assert log.messages == expected_messages


def test_init_sets_ignore_comments(mock_reader_b):
    """
    Tests that the ignore_comments parameter is correctly stored regardless of caching state.
    """
    # Case 1: Explicitly setting ignore_comments to False
    parser_false = FortranParser(mock_reader_b, ignore_comments=False)
    assert parser_false.ignore_comments is False

    # Case 2: Explicitly setting ignore_comments to False (after a cache hit/miss)
    # Note: The logic of the init function doesn't depend on the cache state for this attribute.
    parser_false_2 = FortranParser(mock_reader_b, ignore_comments=False)
    assert parser_false_2.ignore_comments is False

    # Case 3: Default value (True)
    parser_default = FortranParser(mock_reader_b)
    assert parser_default.ignore_comments is True
