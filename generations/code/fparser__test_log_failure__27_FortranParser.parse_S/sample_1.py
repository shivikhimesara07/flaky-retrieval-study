import pytest
import logging
from unittest.mock import Mock, MagicMock
import sys
import io

# Assuming the project structure allows for these imports
# Since we are writing tests *for* the project, we must simulate the imports.
# We will use the provided definitions and assume they are available.
from fparser.one.parsefortran import FortranParser
from fparser.one.block_statements import BeginSource # We must mock this dependency

# --- Setup Helpers ---

def setup_parser(mock_reader):
    """Helper function to instantiate FortranParser with a mock reader."""
    # We must initialize the parser such that self.block is None
    # to test the 'parse' method's core logic path.
    parser = FortranParser(mock_reader, ignore_comments=True)
    # Manually clear any potential cache entries if the constructor logic
    # were more complex, but given the provided constructor, this is fine.
    parser.cache = {}
    parser.block = None
    return parser

# --- Fixtures ---

@pytest.fixture
def mock_reader():
    """Provides a fully mocked reader object."""
    m = Mock()
    # Mock the necessary methods used in error handling
    m.format_message = Mock(return_value="FATAL MESSAGE")
    m.reader = None # Default state for the last iteration
    return m

@pytest.fixture
def mock_begin_source(monkeypatch):
    """Fixture to patch BeginSource globally."""
    return monkeypatch.setattr('fparser.one.parsefortran.BeginSource', Mock())

@pytest.fixture
def capture_logs(mocker):
    """Fixture to capture logs from the specific module."""
    # We need to get the logger used inside FortranParser
    logger = logging.getLogger('fparser.one.parsefortran')
    
    # Ensure the logger is configured to capture everything
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG)
    logger.addHandler(handler)

    yield logger

    # Cleanup
    handler.close()
    logger.removeHandler(handler)


# --- Tests ---

def test_parse_success_path(mock_reader, mock_begin_source):
    """
    Test case where BeginSource successfully initializes the block.
    """
    # Arrange
    mock_begin_source.return_value = MagicMock()
    parser = setup_parser(mock_reader)

    # Act
    result = parser.parse()

    # Assert
    # 1. BeginSource was called
    mock_begin_source.assert_called_once_with(parser)
    # 2. The block was set (implied by the return value/internal state, though we can't check private state easily)
    # We rely on the fact that the function completes without error.
    assert result is None


def test_parse_cache_hit(mock_reader):
    """
    Test case where self.block is already set (cache hit).
    """
    # Arrange
    parser = setup_parser(mock_reader)
    # Manually simulate the cache hit state
    parser.block = Mock()

    # Act
    result = parser.parse()

    # Assert
    # The function should return immediately without calling BeginSource
    assert result is None


def test_parse_keyboard_interrupt(mock_reader, mock_begin_source):
    """
    Test case where parsing is interrupted by KeyboardInterrupt.
    """
    # Arrange
    # Make BeginSource raise KeyboardInterrupt
    mock_begin_source.side_effect = KeyboardInterrupt
    parser = setup_parser(mock_reader)

    # Act & Assert
    with pytest.raises(KeyboardInterrupt):
        parser.parse()
    
    mock_begin_source.assert_called_once_with(parser)


def test_parse_general_exception_single_iteration_success(mock_reader, mock_begin_source, mocker):
    """
    Test the error path when BeginSource raises an exception, but
    the reader state is immediately exhausted (reader.reader is None).
    """
    # Arrange
    mock_exception = Exception("Parsing failed hard")
    mock_begin_source.side_effect = mock_exception
    
    # Ensure the reader object itself is the last one, so reader.reader is None
    mock_reader.reader = None 
    
    parser = setup_parser(mock_reader)
    
    # Mock the logger to capture calls
    mock_logger = mocker.patch('fparser.one.parsefortran.logging.getLogger', 
                                return_value=MagicMock())
    
    # Act & Assert
    with pytest.raises(Exception) as excinfo:
        parser.parse()
    
    # Assert
    assert excinfo.value == mock_exception
    
    # Check logging sequence:
    # 1. Critical message generated (FATAL ERROR)
    mock_logger.return_value.critical.assert_called_once() 
    
    # 2. Debug log ('An error occurred...')
    mock_logger.return_value.debug.assert_called_once()
    
    # 3. Critical STOPPED PARSING
    mock_logger.return_value.critical.assert_called_with('STOPPED PARSING')


def test_parse_general_exception_multiple_iterations(mock_reader, mock_begin_source, mocker):
    """
    Test the error path when BeginSource raises an exception, and the
    reader object chain is not exhausted (multiple calls to reader.reader are made).
    """
    # Arrange
    mock_exception = ValueError("Lexical error")
    mock_begin_source.side_effect = mock_exception
    
    # Setup the reader chain:
    # The parser starts with mock_reader.
    # The error loop needs to continue until the last item, which has reader = None.
    
    # We need a mock reader object to represent the subsequent read steps
    mock_subsequent_reader = Mock()
    mock_subsequent_reader.reader = None
    mock_reader.reader = mock_subsequent_reader
    
    # The error handling loop runs:
    # 1. reader = mock_reader (check)
    # 2. reader = mock_reader.reader (mock_subsequent_reader)
    # 3. reader = mock_subsequent_reader.reader (None) -> Loop terminates.
    
    parser = setup_parser(mock_reader)

    mock_logger = mocker.patch('fparser.one.parsefortran.logging.getLogger', 
                                return_value=MagicMock())

    # Act & Assert
    with pytest.raises(ValueError) as excinfo:
        parser.parse()

    # Assert
    assert excinfo.value == mock_exception

    # The error loop executes exactly twice (once for the initial reader, once for the subsequent one)
    # The loop continues until reader becomes None.
    
    # Critical message is generated for EACH line in the loop
    # The loop runs 2 times (initial mock_reader, subsequent mock_subsequent_reader)
    assert mock_reader.format_message.call_count == 2
    
    # Total critical logs: 2 messages + STOPPED PARSING
    # Note: The logger call happens inside the loop (2 times) + after the loop (1 time)
    mock_logger.return_value.critical.call_count == 3
    
    # Check if the final 'STOPPED PARSING' message was logged
    calls = [call[0][0] for call in mock_logger.return_value.critical.call_args_list]
    assert 'STOPPED PARSING' in calls[-1]

def test_parse_error_loop_terminates_correctly(mock_reader, mock_begin_source, mocker):
    """
    Ensure the error handling loop terminates when reader.reader is None.
    """
    # Arrange
    mock_exception = RuntimeError("Test error")
    mock_begin_source.side_effect = mock_exception
    
    # Set up the chain where the second reader points to None
    mock_subsequent_reader = Mock()
    mock_subsequent_reader.reader = None
    mock_reader.reader = mock_subsequent_reader
    
    parser = setup_parser(mock_reader)
    
    # Act
    with pytest.raises(RuntimeError):
        parser.parse()
    
    # Assert
    # The loop ran twice (once for mock_reader, once for mock_subsequent_reader)
    assert mock_reader.format_message.call_count == 2
