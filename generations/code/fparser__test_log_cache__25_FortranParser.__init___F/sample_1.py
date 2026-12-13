import pytest
import logging
from fparser.one.parsefortran import FortranParser

# Helper class for testing readers
class DummyReader:
    def __init__(self, reader_id):
        self.id = reader_id

    def __call__(self):
        # Minimal methods required if the parser uses them, although not directly tested here
        return iter(['test'])

# Mock the logger context for cleaner assertion checks
@pytest.fixture
def log_capture(caplog):
    """Fixture to capture log messages."""
    caplog.set_level(logging.DEBUG)
    return caplog

def setup_parser_with_cache(reader_id, cached_block=None, cached_is_analyzed=False):
    """
    Creates a mock parser instance ready to be used in cache tests.
    We must manually set up the cache structure to simulate the class behavior.
    """
    parser = FortranParser()
    parser.cache = {}
    
    # Create a mock parser object that will be stored in the cache
    if cached_block is not None:
        mock_cached_parser = type('MockCache', (FortranParser,), {
            'block': cached_block,
            'is_analyzed': cached_is_analyzed
        })()
    else:
        mock_cached_parser = None
        
    # Manually inject the mock cache state if needed
    if mock_cached_parser:
        parser.cache[reader_id] = mock_cached_parser
        
    return parser, mock_cached_parser

def test_init_cache_miss_initialization(log_capture):
    """
    Tests initialization when the reader ID is not found in the cache.
    Checks that the parser is added to the cache and initialized state is correct.
    """
    reader = DummyReader('test_reader_1')
    
    # 1. First call (Cache Miss)
    parser1 = FortranParser(reader)
    
    # Assert internal state
    assert parser1.reader is reader
    assert parser1.block is None
    assert parser1.is_analyzed is False
    assert parser1.cache.get('test_reader_1') is parser1
    
    # Assert logging (no 'using cached' message)
    log_messages = [record.message for record in log_capture.records]
    assert 'using cached test_reader_1' not in log_messages

    # 2. Second call (Cache Miss for a different reader ID)
    reader2 = DummyReader('test_reader_2')
    parser2 = FortranParser(reader2)
    
    # Assert that parser2 is also in the cache
    assert 'test_reader_2' in parser2.cache

def test_init_cache_hit_state_copy(log_capture):
    """
    Tests initialization when the reader ID is found in the cache.
    Checks that state is copied and the 'using cached' message is logged.
    """
    reader_id = 'cached_reader'
    
    # Setup: Manually pre-populate the cache with a mock object
    cached_block = [1, 2, 3]
    cached_is_analyzed = True
    
    # Create the mock cached object
    mock_cached_parser = type('MockCache', (FortranParser,), {
        'block': cached_block,
        'is_analyzed': cached_is_analyzed
    })()
    
    # Setup the target parser instance
    parser_target = FortranParser()
    parser_target.cache = {reader_id: mock_cached_parser}
    
    # Use a dummy reader object matching the cached ID
    reader = DummyReader(reader_id)

    # 1. Second call (Cache Hit)
    parser = FortranParser(reader)

    # Assert internal state reflects the cached object
    assert parser.block is cached_block
    assert parser.is_analyzed is cached_is_analyzed
    
    # Ensure the parser instance itself was NOT added to the cache (only the mock was there)
    # This confirms the cache was used, not overwritten.
    assert parser.cache[reader_id] is mock_cached_parser
    
    # Assert logging
    log_messages = [record.message for record in log_capture.records]
    assert 'using cached cached_reader' in log_messages


def test_init_ignore_comments_setting():
    """
    Tests that the ignore_comments parameter is correctly assigned, 
    regardless of cache status.
    """
    reader = DummyReader('test_reader')
    
    # Case 1: True
    parser_true = FortranParser(reader, ignore_comments=True)
    assert parser_true.ignore_comments is True

    # Case 2: False
    parser_false = FortranParser(reader, ignore_comments=False)
    assert parser_false.ignore_comments is False

    # Case 3: Default (True)
    parser_default = FortranParser(reader)
    assert parser_default.ignore_comments is True
