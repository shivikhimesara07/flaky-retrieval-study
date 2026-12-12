import pytest
import logging
from unittest.mock import MagicMock, patch

# Assuming the necessary environment setup for imports
from fparser.one.parsefortran import FortranParser

# Helper class mimicking the reader object
class Readerlike(object):
    def __init__(self, reader_id):
        self.id = reader_id
    def next(self):
        yield 'NOT A THING'
        raise StopIteration

@pytest.fixture
def log_fixture(caplog):
    """Fixture to capture logging messages."""
    with caplog.at_level(logging.DEBUG) as caplog_context:
        yield caplog_context

def test_init_cache_miss(log_fixture):
    '''
    Tests initialization when the reader ID is not found in the cache.
    The parser should be added to the cache, and internal state should be default.
    '''
    reader_id = 'unique_reader_1'
    reader = Readerlike(reader_id)

    # Since FortranParser uses a cache, we instantiate it
    parser = FortranParser(reader)

    # 1. State checks (Cache Miss)
    assert parser.reader is reader
    assert parser.cache is not None
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.ignore_comments is True # Default argument check
    assert parser in parser.cache # Check if it was added to cache

    # 2. Logging check
    assert 'using cached' not in log_fixture.text
    # Ensure DEBUG level was set (implicitly handled by the initialization logic)


def test_init_cache_hit(log_fixture):
    '''
    Tests initialization when the reader ID is found in the cache.
    The parser should retrieve block and analyzed state from the cached object.
    '''
    reader_id = 'cached_reader_2'
    reader = Readerlike(reader_id)

    # 1. Setup: Create a mock parser to act as the cached object
    mock_cached_parser = MagicMock(spec=FortranParser)
    mock_cached_parser.block = 'some_cached_block'
    mock_cached_parser.is_analyzed = True

    # 2. Setup: Manually populate the cache attribute of FortranParser
    # Note: We must simulate the class structure here since we are testing __init__
    parser = FortranParser.__new__(FortranParser)
    parser.cache = {}
    parser.cache[reader_id] = mock_cached_parser

    # 3. Execution: Initialize the new parser instance
    parser = FortranParser(reader)

    # 4. State checks (Cache Hit)
    assert parser.reader is reader
    assert parser.block == 'some_cached_block'
    assert parser.is_analyzed is True
    assert parser.ignore_comments is True

    # 5. Logging check
    assert 'using cached cached_reader_2' in log_fixture.text


def test_init_override_ignore_comments(log_fixture):
    '''
    Tests that the ignore_comments parameter can be correctly overridden.
    '''
    reader_id = 'comment_test'
    reader = Readerlike(reader_id)

    # Test with False
    parser_no_comments = FortranParser(reader, ignore_comments=False)
    assert parser_no_comments.ignore_comments is False

    # Test with True (default)
    parser_with_comments = FortranParser(reader, ignore_comments=True)
    assert parser_with_comments.ignore_comments is True


def test_init_logging_level_set(log_fixture):
    '''
    Tests that the logging level is explicitly set to DEBUG upon initialization.
    (This is complex to test globally, so we verify the state of the logger.)
    '''
    reader_id = 'logging_test'
    reader = Readerlike(reader_id)

    # We use a specific logger name to check the change
    logger = logging.getLogger('fparser.one.parsefortran')

    # Reset level before test to ensure clean slate
    logger.setLevel(logging.WARNING)

    parser = FortranParser(reader)

    # Verify that the level was set to DEBUG
    assert logger.level == logging.DEBUG
