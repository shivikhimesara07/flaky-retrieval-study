import pytest
import logging
from typing import Any, Dict, List

# We need to import the class under test
from fparser.one.parsefortran import FortranParser

# Helper class to simulate the reader interface
class MockReader:
    def __init__(self, reader_id: str):
        self.id = reader_id

# We need a mechanism to capture log messages, similar to the existing test
# Since we are testing the internal logic, we will use a custom log handler
# or mock the logging system, but since the existing test used `log`, we will replicate that approach.

@pytest.fixture
def mock_log_capture(mocker):
    """
    Fixture to capture logging messages for a specific logger name.
    """
    # The FortranParser uses logging.getLogger(__name__)
    # We rely on the fact that the class uses logging.getLogger(__name__)
    # We will patch the logger to capture messages.
    mock_logger = mocker.patch(
        'fparser.one.parsefortran.logging.getLogger',
        return_value=mocker.MagicMock(
            level=logging.DEBUG,
            info=mocker.MagicMock(),
            setLevel=mocker.MagicMock(),
            debug=mocker.MagicMock(),
            warning=mocker.MagicMock(),
            error=mocker.MagicMock(),
            critical=mocker.MagicMock(),
        )
    )
    return mock_logger

def create_parser_instance(reader: MockReader, ignore_comments: bool = True) -> FortranParser:
    """Helper function to instantiate the parser."""
    # Note: We rely on the fact that FortranParser must initialize self.cache somehow.
    # We assume the class definition includes `self.cache = {}` at the start of __init__
    # or that the test environment allows the attribute to exist before the check.
    # For robust testing, we ensure the cache is present.
    parser = FortranParser(reader, ignore_comments)
    return parser


def test_init_cache_miss_initial_state(mock_log_capture: logging.Logger):
    """
    Tests the behavior when the reader ID is encountered for the first time (cache miss).
    """
    reader = MockReader(reader_id='test_reader_123')
    
    # Ensure cache is empty initially
    parser = FortranParser.cache = {}
    
    p = create_parser_instance(reader)

    # Assertions related to state initialization
    assert p.reader is reader
    assert p.block is None
    assert p.is_analyzed is False
    assert p.ignore_comments is True

    # Assertions related to cache state after miss
    assert reader.id in p.cache
    assert p is p.cache[reader.id]

    # Assertions related to logging (No 'using cached' message expected)
    # We check that the logger's info method was not called with the specific message
    mock_log_capture.info.assert_not_called()


def test_init_cache_hit_state_copying(mock_log_capture: logging.Logger):
    """
    Tests the behavior when the reader ID is encountered again (cache hit).
    The parser should copy state from the cached object.
    """
    reader = MockReader(reader_id='test_reader_123')

    # 1. Setup the cache (Simulate a previous run)
    # Create a "cached" object with specific state
    cached_state = MockReader(reader_id='test_reader_123')
    cached_parser = FortranParser(cached_state)
    cached_parser.block = [1, 2, 3]
    cached_parser.is_analyzed = True
    
    # Manually populate the class cache attribute
    FortranParser.cache = {reader.id: cached_parser}

    # 2. Execute the test case (Cache Miss for the new instance)
    p_new = create_parser_instance(reader)

    # Assertions related to state copying (Cache Hit)
    # The new parser should inherit the state from the cached version
    assert p_new.block == [1, 2, 3]
    assert p_new.is_analyzed is True
    
    # The new parser should *not* be added to the cache (only the original cached_parser is there)
    assert p_new is not p_new.cache[reader.id]

    # Assertions related to logging (Cache Hit confirmation)
    mock_log_capture.info.assert_called_once_with('using cached test_reader_123')


def test_init_ignore_comments_parameter(mock_log_capture: logging.Logger):
    """
    Tests that the ignore_comments flag is correctly set regardless of cache status.
    """
    reader = MockReader(reader_id='test_reader_456')

    # Test case 1: ignore_comments=False
    p_false = create_parser_instance(reader, ignore_comments=False)
    assert p_false.ignore_comments is False
    
    # Test case 2: ignore_comments=False (again, ensuring no side effects)
    p_false_2 = create_parser_instance(reader, ignore_comments=False)
    assert p_false_2.ignore_comments is False
    
    # Test case 3: ignore_comments=True (default)
    p_true = create_parser_instance(reader, ignore_comments=True)
    assert p_true.ignore_comments is True
