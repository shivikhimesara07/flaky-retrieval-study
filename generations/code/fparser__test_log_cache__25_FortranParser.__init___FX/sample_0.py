import pytest
import logging
from fparser.one.parsefortran import FortranParser

# Helper class mimicking the required interface for the reader
class Readerlike(object):
    def __init__(self, reader_id):
        self.id = reader_id

    def next(self):
        # Minimal implementation required for the method signature, though not used in __init__
        yield 'NOT A THING'
        raise StopIteration

# Mock class structure for testing cache hits
class MockParser:
    def __init__(self, block=None, is_analyzed=False):
        self.block = block
        self.is_analyzed = is_analyzed

# Patching the FortranParser to ensure it has a cache attribute for testing
# In a real scenario, this might be initialized in __init__, but we ensure it exists for testing.
def setup_parser_with_cache(FortranParserClass):
    def wrapper(self, *args, **kwargs):
        if not hasattr(self, 'cache'):
            self.cache = {}
        return FortranParserClass.__init__(self, *args, **kwargs)
    return wrapper

# Apply the patch/setup function to FortranParser for testing purposes
FortranParser.__init__ = setup_parser_with_cache(FortranParser)


def test_init_cache_miss_default_comments(caplog):
    """
    Tests initial creation when no cache entry exists (cache miss).
    """
    caplog.set_level(logging.DEBUG)
    reader = Readerlike('unique_id')
    
    # Initialize the parser
    parser = FortranParser(reader)

    # Assert cache miss state
    assert parser.ignore_comments is True
    assert parser.block is None
    assert parser.is_analyzed is False
    assert 'unique_id' in parser.cache
    assert parser.cache['unique_id'] is parser

    # Assert logging (should not log 'using cached')
    assert 'using cached unique_id' not in caplog.text
    
    # Check that a debug log entry exists (because logging is set to DEBUG)
    assert any("DEBUG" in record.levelname for record in caplog.records)


def test_init_cache_miss_custom_comments(caplog):
    """
    Tests initial creation when ignore_comments is explicitly False.
    """
    caplog.set_level(logging.DEBUG)
    reader = Readerlike('custom_id')
    
    # Initialize the parser with ignore_comments=False
    parser = FortranParser(reader, ignore_comments=False)

    # Assert custom state
    assert parser.ignore_comments is False
    assert parser.block is None
    assert parser.is_analyzed is False
    assert 'custom_id' in parser.cache
    
    # Assert logging (should not log 'using cached')
    assert 'using cached custom_id' not in caplog.text


def test_init_cache_hit(caplog):
    """
    Tests creation when a cache entry for the reader ID already exists (cache hit).
    """
    caplog.set_level(logging.DEBUG)
    reader = Readerlike('cached_id')
    
    # 1. Simulate a previous parser creation (Cache Miss setup)
    # We manually create a mock parser and populate the cache
    cached_block = [1, 2, 3]
    cached_parser = MockParser(block=cached_block, is_analyzed=True)
    
    # Create a dummy instance just to hold the cache
    dummy_parser = FortranParser(reader)
    dummy_parser.cache[reader.id] = cached_parser

    # 2. Instantiate the parser again (Cache Hit)
    parser = FortranParser(reader)

    # Assert cache hit state
    assert parser.ignore_comments is True  # Default value
    assert parser.block is cached_block
    assert parser.is_analyzed is True
    
    # Assert logging
    assert 'using cached cached_id' in caplog.text
    
    # Assert that the parser object itself was *not* stored in the cache,
    # but the cached object was used.
    assert parser.cache[reader.id] is cached_parser


def test_init_cache_hit_with_custom_comments(caplog):
    """
    Tests cache hit behavior while passing custom ignore_comments flag.
    """
    caplog.set_level(logging.DEBUG)
    reader = Readerlike('cached_id_custom')
    
    # 1. Simulate a previous parser creation
    cached_block = "old_block"
    cached_parser = MockParser(block=cached_block, is_analyzed=False)
    
    dummy_parser = FortranParser(reader)
    dummy_parser.cache[reader.id] = cached_parser

    # 2. Instantiate the parser again (Cache Hit) with custom flag
    parser = FortranParser(reader, ignore_comments=False)

    # Assert cache hit state (properties copied from cache)
    assert parser.block is cached_block
    assert parser.is_analyzed is False
    
    # Assert custom state (new attribute set during __init__)
    assert parser.ignore_comments is False
    
    # Assert logging
    assert 'using cached cached_id_custom' in caplog.text
