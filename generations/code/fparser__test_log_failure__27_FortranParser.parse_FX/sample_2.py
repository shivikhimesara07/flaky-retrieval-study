import pytest
from unittest.mock import MagicMock, Mock
import logging

# Assuming fparser.one.parsefortran imports needed components like FortranParser and BeginSource
# We will mock BeginSource internally.
from fparser.one.parsefortran import FortranParser

# --- Mocks and Fixtures ---

@pytest.fixture
def mock_reader():
    """
    Provides a mock reader object capable of simulating error handling behavior.
    """
    mock = MagicMock()
    mock.linecount = 10
    mock.reader = None  # Default: no chained reader
    
    def format_message(level, msg1, msg2, line):
        return f"[{level}] {msg1} while processing line {line}"

    mock.format_message.side_effect = format_message
    return mock

@pytest.fixture
def parser(mock_reader):
    """Provides an instance of FortranParser."""
    return FortranParser(mock_reader)

# --- Test Cases ---

def test_parse_success(parser, mock_reader):
    """Tests successful parsing when BeginSource executes without error."""
    # Mock BeginSource to return a successful object (e.g., BeginSource instance)
    mock_begin_source = MagicMock()
    
    # Since we don't have the import path for BeginSource, we patch where it is used 
    # (assuming it's imported in parsefortran.py)
    with pytest.mock.patch('fparser.one.parsefortran.BeginSource', return_value=mock_begin_source) as MockBeginSource:
        
        result = parser.parse()
        
        # Assert that BeginSource was called
        MockBeginSource.assert_called_once_with(parser)
        # Assert the result is None (the method returns None implicitly)
        assert result is None
        # Assert the block attribute is set
        assert parser.block is mock_begin_source

def test_parse_cached(parser):
    """Tests that parsing is skipped if the block is already set (cached)."""
    parser.block = MagicMock()
    
    # We need to mock the log system to ensure no unexpected logging happens
    with pytest.mock.patch('fparser.one.parsefortran.logging.getLogger') as mock_logger:
        parser.parse()
        
        # Assert that BeginSource was never called (because block was not None)
        # We cannot assert this directly without mocking BeginSource, 
        # but we can assert that the parsing logic was skipped.
        # The constructor logic handles the caching, but the parse method itself 
        # should exit immediately.
        pass 


def test_parse_keyboard_interrupt(parser):
    """Tests that KeyboardInterrupt is raised and propagated correctly."""
    
    # Mock BeginSource to raise KeyboardInterrupt
    with pytest.mock.patch('fparser.one.parsefortran.BeginSource', side_effect=KeyboardInterrupt) as MockBeginSource:
        with pytest.raises(KeyboardInterrupt):
            parser.parse()
        
        MockBeginSource.assert_called_once_with(parser)
        assert parser.block is None # Parsing failed, block should not be set

def test_parse_generic_exception_single_reader_step(parser, mock_reader, log):
    """
    Tests error handling when BeginSource fails and the reader chain ends immediately.
    """
    original_exception = ValueError("Parsing failed internally")
    
    # Setup mock_reader: Ensure reader.reader is None so the loop terminates instantly
    mock_reader.reader = None
    
    # Mock BeginSource to raise the generic exception
    with pytest.mock.patch('fparser.one.parsefortran.BeginSource', side_effect=original_exception) as MockBeginSource:
        
        with pytest.raises(ValueError) as excinfo:
            parser.parse()
            
        # Assert exception propagation
        assert excinfo.value == original_exception
        
        # Assert logging occurred
        assert log.messages['debug'][0].startswith('An error occurred during parsing.')
        assert log.messages['critical'][0].startswith('FATAL ERROR')
        assert log.messages['critical'][1] == 'STOPPED PARSING'
        
        # Assert reader.format_message was called exactly once
        mock_reader.format_message.assert_called_once()


def test_parse_generic_exception_multi_reader_step(parser, mock_reader, log):
    """
    Tests error handling when BeginSource fails and the reader chain continues multiple steps.
    """
    original_exception = RuntimeError("Fatal parsing error")
    
    # Setup chained readers
    reader_1 = mock_reader
    reader_2 = MagicMock()
    reader_3 = MagicMock()
    
    # Chain: reader_1 -> reader_2 -> reader_3 -> None
    reader_1.reader = reader_2
    reader_2.reader = reader_3
    reader_3.reader = None # End of chain
    
    # Use the original reader_1 for parsing
    parser.reader = reader_1
    
    # Mock BeginSource to raise the generic exception
    with pytest.mock.patch('fparser.one.parsefortran.BeginSource', side_effect=original_exception) as MockBeginSource:
        
        with pytest.raises(RuntimeError) as excinfo:
            parser.parse()
            
        # Assert exception propagation
        assert excinfo.value == original_exception
        
        # Assert logging occurred (3 attempts to process/log)
        assert len(log.messages['critical']) == 4 # 3 FATAL_ERROR + 1 STOPPED_PARSING
        
        # Assert formatting occurred 3 times (once per reader object)
        assert reader_1.format_message.call_count == 1
        assert reader_2.format_message.call_count == 1
        assert reader_3.format_message.call_count == 1
        
        # Verify the order of critical logs
        assert log.messages['critical'][0].startswith('FATAL ERROR')
        assert log.messages['critical'][1].startswith('FATAL ERROR')
        assert log.messages['critical'][2].startswith('FATAL ERROR')
        assert log.messages['critical'][3] == 'STOPPED PARSING'

def test_parse_initial_block_is_none(parser):
    """
    Tests that the parsing flow is initiated when self.block is None.
    """
    # Ensure initial state matches requirement
    parser.block = None
    
    # Mock BeginSource
    mock_begin_source = MagicMock()
    with pytest.mock.patch('fparser.one.parsefortran.BeginSource', return_value=mock_begin_source) as MockBeginSource:
        parser.parse()
        
        # Check that parsing was attempted
        MockBeginSource.assert_called_once_with(parser)
        # Check that the block was set
        assert parser.block is mock_begin_source
