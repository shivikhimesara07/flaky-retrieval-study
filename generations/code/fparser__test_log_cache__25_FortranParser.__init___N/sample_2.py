import pytest
from unittest.mock import MagicMock, Mock, patch
import logging

# Assuming the structure is correct for local import
# In a real project, this would be fparser.one.parsefortran
from fparser.one.parsefortran import FortranParser

# Set up a basic mock reader object
@pytest.fixture
def mock_reader():
    reader = MagicMock()
    reader.id = "test_reader_id"
    return reader

# --- Test Cases ---

def test_init_cache_miss(mock_reader):
    """
    Tests initialization when the reader ID is not in the cache (Cache Miss).
    Should set block=None and is_analyzed=False, and register self in cache.
    """
    # Initialize the parser
    parser = FortranParser(mock_reader)

    # Check basic assignments
    assert parser.reader == mock_reader
    assert parser.ignore_comments is True  # Default value check
    assert parser.block is None
    assert parser.is_analyzed is False

    # Check cache mechanism (Cache Miss path)
    # We need to manually access the cache dictionary to verify insertion
    assert parser.reader.id in parser.cache
    assert parser in parser.cache[mock_reader.id]


def test_init_cache_hit(mock_reader):
    """
    Tests initialization when the reader ID is in the cache (Cache Hit).
    Should retrieve state from the cached object.
    """
    # 1. Setup the cache state
    # Create a mock object that represents the cached parser
    mock_cached_parser = Mock()
    mock_cached_parser.block = "cached_block_data"
    mock_cached_parser.is_analyzed = True
    mock_cached_parser.reader.id = mock_reader.id

    # 2. Manually prime the cache on the parser instance
    parser_instance = FortranParser()
    parser_instance.cache = {mock_reader.id: mock_cached_parser}

    # 3. Run the initialization for the new parser
    new_parser = FortranParser(mock_reader)

    # Check basic assignments
    assert new_parser.reader == mock_reader
    assert new_parser.ignore_comments is True

    # Check state retrieval (Cache Hit path)
    assert new_parser.block == "cached_block_data"
    assert new_parser.is_analyzed is True

    # Check that the new parser was NOT added to the cache
    assert len(new_parser.cache) == 1 # Only the original mock is there


def test_init_with_explicit_ignore_comments(mock_reader):
    """
    Tests that the ignore_comments argument is correctly stored.
    """
    # Test False
    parser_false = FortranParser(mock_reader, ignore_comments=False)
    assert parser_false.ignore_comments is False

    # Test True
    parser_true = FortranParser(mock_reader, ignore_comments=True)
    assert parser_true.ignore_comments is True


# --- Edge Case Testing ---

@patch('fparser.one.parsefortran.logging.getLogger')
def test_init_logging_on_cache_miss(mock_get_logger, mock_reader):
    """
    Verifies that the logger is configured and an 'info' message is not logged
    on a cache miss (which is the expected behavior, though the provided code
    only logs *on* cache hit).
    """
    # Initialize the parser (cache miss)
    parser = FortranParser(mock_reader)

    # The implementation sets the level to DEBUG immediately, but doesn't log a miss message.
    # We primarily check that the logging mechanism is accessed.
    mock_get_logger.return_value.setLevel.assert_called_with(logging.DEBUG)


@patch('fparser.one.parsefortran.logging.getLogger')
def test_init_logging_on_cache_hit(mock_get_logger, mock_reader):
    """
    Verifies that the logger is configured and an 'info' message is logged on a cache hit.
    """
    # 1. Setup the cache state
    mock_cached_parser = MagicMock()
    mock_cached_parser.reader.id = mock_reader.id

    # 2. Manually prime the cache
    parser_instance = FortranParser()
    parser_instance.cache = {mock_reader.id: mock_cached_parser}

    # 3. Run the initialization (cache hit)
    new_parser = FortranParser(mock_reader)

    # Check if the info message was logged
    mock_get_logger.return_value.info.assert_called_with('using cached %s', (mock_reader.id))
