import pytest
import logging
from unittest import mock
from fparser.one.parsefortran import FortranParser

# --- Helper Classes ---

class MockReader:
    """A dummy reader that satisfies the requirements (having an id)."""
    def __init__(self, identifier):
        self.id = identifier
        self.read_state = None

class MockCachedParser:
    """A dummy object representing a previously cached FortranParser."""
    def __init__(self, block, is_analyzed):
        self.block = block
        self.is_analyzed = is_analyzed

# --- Fixtures ---

@pytest.fixture
def mock_log(mocker):
    """Fixture to capture log messages."""
    # We mock the specific logger used in the class definition
    logger = logging.getLogger('fparser.one.parsefortran')
    # We capture the logger object itself to inspect its calls
    return logger

@pytest.fixture
def setup_parser_instance(mock_log):
    """
    Provides a fresh, empty FortranParser instance ready for testing.
    We need to manually initialize the cache for the test to function.
    """
    # Create a mock instance and manually set the cache
    parser = FortranParser()
    parser.cache = {}
    parser.reader = None  # Will be set in the test case
    return parser

# --- Tests ---

def test_init_fresh_instance_no_cache_hit(setup_parser_instance, mock_log):
    """
    Tests that when no cached instance exists, the parser is initialized correctly 
    and stored in the cache.
    """
    parser = setup_parser_instance
    reader = MockReader(identifier='test_reader_id')

    # Act
    parser.reader = reader
    parser.cache = {}  # Ensure clean slate
    
    # We need to call the method manually if we didn't define a helper
    # In a real test environment, the constructor would run, but here we simulate the state changes.
    parser.__init__(reader, ignore_comments=True)

    # Assert 1: State initialization (New instance)
    assert parser.block is None
    assert parser.is_analyzed is False
    
    # Assert 2: Cache storage
    assert parser in parser.cache[reader.id]
    assert len(parser.cache[reader.id]) == 1

    # Assert 3: Logging (No cache hit should not trigger the INFO log)
    # Check that the specific cache-hit message was not logged
    mock_log.info.assert_not_called()
    
    # Assert 4: Reader and ignore_comments
    assert parser.reader is reader
    assert parser.ignore_comments is True


def test_init_cache_hit_state_transfer(setup_parser_instance, mock_log):
    """
    Tests that when a cached instance exists, the new parser inherits state 
    (block and is_analyzed) and logs an INFO message.
    """
    # 1. Setup the cache state (Pre-populate the cache)
    reader = MockReader(identifier='cached_id')
    
    # Create the 'original' cached object
    cached_object = MockCachedParser(block={'data': 1}, is_analyzed=True)
    
    # Create the parser instance
    parser = FortranParser()
    parser.cache = {reader.id: [cached_object]} # Note: the implementation assumes it's a list/set
    
    # 2. Act: Run __init__
    parser.reader = reader
    parser.__init__(reader, ignore_comments=True)
    
    # 3. Assert: State transfer
    # The new instance should inherit the state from the cached object
    assert parser.block is not None
    assert parser.block == cached_object.block
    assert parser.is_analyzed is True
    
    # 4. Assert: Logging
    # Check that the cache hit message was logged
    mock_log.info.assert_called_with('using cached cached_id')
    
    # Assert 5: New state attributes are untouched
    assert parser.ignore_comments is True


def test_init_ignore_comments_parameter(setup_parser_instance):
    """
    Tests that the ignore_comments parameter is set correctly.
    """
    parser = setup_parser_instance
    reader = MockReader(identifier='test_id')
    parser.reader = reader
    
    # Test Case 1: Explicit False
    parser.__init__(reader, ignore_comments=False)
    assert parser.ignore_comments is False

    # Test Case 2: Explicit True
    parser = setup_parser_instance
    parser.reader = reader
    parser.__init__(reader, ignore_comments=True)
    assert parser.ignore_comments is True

    # Test Case 3: Default behavior (implicitly True)
    parser = setup_parser_instance
    parser.reader = reader
    parser.__init__(reader)
    assert parser.ignore_comments is True
