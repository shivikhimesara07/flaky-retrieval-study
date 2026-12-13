import pytest
import logging
from unittest.mock import MagicMock, patch

# Assuming the structure is such that we can import the necessary components.
# We must mock BeginSource since we don't have its definition.
# We rely on the provided context where FortranParser is available.
from fparser.one.parsefortran import FortranParser

# Mock BeginSource for testing purposes
class MockBeginSource:
    def __init__(self, parser):
        pass

# Patch the dependency before tests run
@pytest.fixture(autouse=True)
def mock_begin_source(mocker):
    # Ensure that whenever FortranParser tries to instantiate BeginSource, 
    # it uses our mock.
    mock_class = mocker.patch('fparser.one.parsefortran.BeginSource', MockBeginSource)
    return mock_class

def setup_parser(mock_reader, block=None, cached=False):
    """Helper to set up a FortranParser instance with controlled state."""
    parser = FortranParser(mock_reader)
    
    # Manually set internal state for controlled testing
    parser.cache = {}
    if cached:
        # Simulate a cache hit where self.block is already set
        parser.cache[mock_reader.id] = MagicMock()
        parser.block = MagicMock()
    
    return parser

def test_parse_success(mock_begin_source, mocker):
    """Test case where BeginSource successfully initializes and parsing completes."""
    mock_reader = MagicMock()
    
    # Ensure the mock BeginSource is used
    parser = FortranParser(mock_reader)
    
    # We need to ensure BeginSource is called when self.block is None
    # We temporarily reset the mock to ensure we are testing the fresh path
    mock_begin_source.reset_mock()
    
    result = parser.parse()
    
    # Assertions
    assert result is None
    # Check that BeginSource was called
    mock_begin_source.assert_called_once_with(parser)
    # Check that self.block was set
    assert parser.block is not None

def test_parse_skip_if_already_analyzed(mock_begin_source, mocker):
    """Test case where parsing is skipped because self.block is already set (cache hit)."""
    mock_reader = MagicMock()
    
    # Setup parser in a 'cached' state
    parser = setup_parser(mock_reader, cached=True)
    
    result = parser.parse()
    
    # Assertions
    assert result is None
    # Check that BeginSource was NOT called
    mock_begin_source.assert_not_called()
    # Check that self.block remains the same (it was set by the mock)
    assert parser.block is not None

def test_parse_keyboard_interrupt_handling(mock_begin_source, mocker):
    """Test case where BeginSource raises KeyboardInterrupt, which must be re-raised."""
    mock_reader = MagicMock()
    
    # Configure BeginSource to raise the interrupt
    mock_begin_source.side_effect = KeyboardInterrupt
    
    parser = FortranParser(mock_reader)
    
    # Assert that the exception is re-raised
    with pytest.raises(KeyboardInterrupt):
        parser.parse()

def test_parse_general_exception_handling(mock_begin_source, mocker, capsys):
    """Test case where a general Exception occurs during BeginSource initialization."""
    mock_reader = MagicMock()
    
    # Setup exception
    error_to_raise = ValueError("Syntax error in file")
    mock_begin_source.side_effect = error_to_raise
    
    parser = FortranParser(mock_reader)
    
    # Spy on logging calls
    logger = logging.getLogger('fparser.one.parsefortran')
    
    # Execute and assert that the exception is re-raised
    with pytest.raises(ValueError) as excinfo:
        parser.parse()

    # Assertions about the error handling path
    assert str(excinfo.value) == "Syntax error in file"
    
    # Check that the reader's fatal message format method was called repeatedly
    # Since the loop runs while reader is not None, and we assume the mock reader 
    # keeps setting reader.reader to None until the loop finishes.
    # We check for at least one call.
    assert mock_reader.format_message.call_count >= 1
    
    # Check logging calls (requires checking the logger state)
    # The error handler logs critical, debug, and critical messages.
    # We use capsys to check the log output if possible, but checking the logger itself is more robust.
    
    # The loop logic:
    # while reader is not None:
    #     reader = reader.reader (which should be None on the last iteration)
    # ...
    # logger.debug('An error occurred during parsing.', exc_info=error)
    # logger.critical('STOPPED PARSING')

    # Check that the logger called 'STOPPED PARSING'
    calls = [
        call for call in logger.critical.call_args_list
        if call[0][0] == 'STOPPED PARSING'
    ]
    assert len(calls) >= 1
    
    # Check that the error was logged in debug (using the specific exception object)
    debug_calls = [
        call for call in logger.debug.call_args_list
        if call[0][0] == 'An error occurred during parsing.'
    ]
    assert len(debug_calls) >= 1

# Note: To run this test file successfully, one must ensure that the fparser 
# package structure and dependencies (like the logging setup) are in place.
