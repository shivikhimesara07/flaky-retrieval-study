import pytest
import logging
from unittest.mock import MagicMock, patch

# Assuming the structure is such that we can import the necessary components
# For testing purposes, we must define or mock dependencies if they are not available in the test environment.
# Since the prompt implies we are within the project structure, we simulate the imports.

# We need a mock of the BeginSource class for dependency injection
class BeginSource:
    pass

# We need the actual class under test
from fparser.one.parsefortran import FortranParser

# Setup logging for tests
logger = logging.getLogger('fparser.one.parsefortran')
logger.setLevel(logging.CRITICAL) # Ensure we capture critical messages easily

@pytest.fixture
def mock_reader():
    """Provides a mock reader object."""
    mock = MagicMock()
    # Mock the underlying reader property used in the error handling cleanup loop
    mock.reader = MagicMock()
    return mock

@pytest.fixture
def parser(mock_reader):
    """Provides a fresh FortranParser instance."""
    # Ensure cache is empty for clean tests
    p = FortranParser(mock_reader)
    p.cache = {}
    return p

@patch('fparser.one.parsefortran.BeginSource')
def test_parse_success(mock_beginsource, parser, mock_reader):
    """Tests the successful completion of parsing."""
    # Setup mock BeginSource to return a mock block object
    mock_block = MagicMock()
    mock_beginsource.return_value = mock_block

    parser.parse()

    # Assert that BeginSource was called
    mock_beginsource.assert_called_once_with(parser)
    # Assert that the block attribute was set
    assert parser.block is mock_block

@patch('fparser.one.parsefortran.BeginSource')
def test_parse_early_exit_if_block_exists(mock_beginsource, parser, mock_reader):
    """Tests that parse exits immediately if self.block is already set."""
    # Pre-set the block
    parser.block = MagicMock()

    parser.parse()

    # Assert that BeginSource was never called
    mock_beginsource.assert_not_called()

@patch('fparser.one.parsefortran.BeginSource')
@patch('fparser.one.parsefortran.logging')
def test_parse_handle_keyboard_interrupt(mock_logging, mock_beginsource, parser, mock_reader):
    """Tests handling of KeyboardInterrupt during parsing."""
    # Make BeginSource raise KeyboardInterrupt
    mock_beginsource.side_effect = KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        parser.parse()

    # Assert that no logging or cleanup happened
    mock_logging.critical.assert_not_called()

@patch('fparser.one.parsefortran.BeginSource')
@patch('fparser.one.parsefortran.logging')
def test_parse_handle_generic_exception_and_cleanup(mock_logging, mock_beginsource, parser, mock_reader):
    """Tests handling of a generic exception, including the cleanup loop."""
    
    # Setup the mock reader to simulate the cleanup loop behavior
    mock_reader.reader.linecount = 10
    
    # Case 1: The cleanup loop runs multiple times before reader becomes None
    # Set the reader object inside the mock to cycle through states:
    # 1. Reader object (for the loop)
    # 2. None (to terminate the loop)
    
    # We need to simulate the `reader.reader` access in the while loop
    mock_reader.side_effect = [
        MagicMock(), # First iteration
        MagicMock(), # Second iteration
        None         # Termination
    ]
    
    # Make BeginSource raise a generic exception
    mock_beginsource.side_effect = ValueError("Simulated parsing error")

    # Run the test, expecting the original exception to be re-raised
    with pytest.raises(ValueError, match="Simulated parsing error"):
        parser.parse()

    # Assert that the cleanup logging happened (3 messages: 2 critical, 1 debug)
    assert mock_logging.critical.call_count == 2
    assert mock_logging.debug.call_count == 1

    # Check the structure of the critical messages (simplified check)
    # The cleanup loop logs FATAL ERROR
    critical_calls = [call[0][0] for call in mock_logging.critical.call_args_list]
    assert any("FATAL ERROR" in msg for msg in critical_calls)
    assert any("STOPPED PARSING" in msg for msg in critical_calls)
