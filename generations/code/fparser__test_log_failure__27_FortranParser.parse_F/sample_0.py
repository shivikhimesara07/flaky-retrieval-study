import pytest
import logging
from unittest import mock
from fparser.one.parsefortran import FortranParser
from fparser.common.readfortran import FortranStringReader
from fparser.common.sources import BeginSource  # Need to import the dependency

# We need a mock/dummy BeginSource class for the tests to run
# In a real project environment, this would be available, but for isolated testing, 
# we ensure it's mocked correctly.

def setup_parser(reader, block=None, is_analyzed=False):
    """Helper function to instantiate FortranParser with specific state."""
    parser = FortranParser(reader)
    # Manually set internal state since the constructor logic is complex and relies on cache
    parser.block = block
    parser.is_analyzed = is_analyzed
    return parser

def test_parse_success_initial_run(mock_begin_source, log):
    """Tests that parsing starts successfully and sets the block."""
    mock_reader = mock.Mock(spec=FortranStringReader)
    
    # Mock BeginSource to return a successful dummy object
    mock_begin_source.return_value = mock.Mock()
    
    parser = setup_parser(mock_reader)
    
    # We must patch the class before the call
    with mock.patch('fparser.one.parsefortran.BeginSource', mock_begin_source):
        parser.parse()
    
    # Assert that BeginSource was called
    mock_begin_source.assert_called_once_with(parser)
    # Assert that the block was set
    assert parser.block is not None
    # Assert that no errors were logged
    assert log.messages['critical'] == []


def test_parse_short_circuits_when_block_exists(log):
    """Tests that parse returns immediately if self.block is already set."""
    mock_reader = mock.Mock(spec=FortranStringReader)
    
    # Create a parser instance with a non-None block
    parser = setup_parser(mock_reader, block=mock.Mock())
    
    parser.parse()
    
    # Since we didn't rely on BeginSource, we check for no activity
    assert log.messages['critical'] == []
    assert log.messages['debug'] == []


def test_parse_handles_keyboard_interrupt(log):
    """Tests that KeyboardInterrupt is raised and re-raised correctly."""
    mock_reader = mock.Mock(spec=FortranStringReader)
    
    # We simulate the interruption happening during the initial block creation
    class InterruptedBeginSource:
        def __init__(self, parser):
            raise KeyboardInterrupt()
            
    # Mock BeginSource to raise KeyboardInterrupt
    with mock.patch('fparser.one.parsefortran.BeginSource', InterruptedBeginSource) as MockBeginSource:
        parser = setup_parser(mock_reader)
        
        with pytest.raises(KeyboardInterrupt):
            parser.parse()
            
        # Ensure no critical logging happened (as the handler should not run)
        assert log.messages['critical'] == []


@mock.patch('fparser.one.parsefortran.BeginSource')
def test_parse_handles_generic_fatal_error(mock_begin_source, log):
    """
    Tests the full error handling path: Exception occurs -> logging loop starts -> re-raises.
    """
    # Setup the reader state for the logging loop
    mock_reader = mock.Mock(spec=FortranStringReader)
    
    # 1. Make BeginSource raise a generic exception
    def faulty_begin_source(parser):
        raise Exception("Simulated Fatal Syntax Error")

    mock_begin_source.side_effect = faulty_begin_source

    # 2. Set up the reader chain:
    # The parsing failure handler calls reader.format_message()
    # The reader object is used to check line counts and format messages.
    
    # The internal state of the parser relies on reader.reader being accessible.
    # We need a chain of readers to simulate the while reader is not None loop.
    
    # Reader 1 (Initial state, raises error)
    reader1 = mock.Mock(spec=FortranStringReader)
    # Reader 2 (The 'next' reader in the chain, which is None)
    reader2 = None 

    # Mock the reader object structure:
    # self.reader = reader1
    # self.reader.reader = reader2
    
    # We need to mock the behavior of format_message
    mock_reader.format_message.side_effect = [
        "FATAL ERROR: Line 123",  # First call
        "FATAL ERROR: Line 124"   # Second call (if the loop was designed to run twice, though the loop condition is `reader is not None`)
    ]
    
    # Since the parsing handler relies on `reader.reader` changing the reader, 
    # we must ensure the mocked reader structure is set up for the loop to terminate.
    mock_reader.reader = reader2 # Set the chain to None
    
    parser = setup_parser(mock_reader)

    # The critical path is when BeginSource raises the exception.
    with pytest.raises(Exception, match="Simulated Fatal Syntax Error"):
        parser.parse()

    # Check the logging sequence (The loop should run at least once)
    assert log.messages['critical'][0].startswith("FATAL ERROR")
    assert log.messages['critical'][1] == "STOPPED PARSING"
    assert log.messages['debug'][0].startswith("An error occurred during parsing.")
    
    # Check that format_message was called at least once
    assert mock_reader.format_message.call_count >= 1
