import pytest
from unittest.mock import MagicMock, Mock
import logging
import sys

# Ensure necessary imports are available
# Assuming fparser.one.parsefortran is structured correctly
try:
    from fparser.one.parsefortran import FortranParser
except ImportError:
    # Fallback for testing environment setup
    class MockFortranParser:
        def __init__(self, reader, ignore_comments=True):
            self.reader = reader
            self.cache = {}
            self.block = None
            self.is_analyzed = False
            self.ignore_comments = ignore_comments
        def parse(self):
            if self.block is not None:
                return
            # We rely on mocking BeginSource in the tests
            try:
                from fparser.one.parsefortran import BeginSource # Placeholder import
                self.block = BeginSource(self)
            except KeyboardInterrupt:
                raise
            except Exception as error:
                reader = self.reader
                logger = logging.getLogger(__name__)
                while reader is not None:
                    # Mock format_message behavior for testing
                    if hasattr(reader, 'format_message'):
                        message = reader.format_message('FATAL ERROR', 'while processing line', reader.linecount, reader.linecount)
                    else:
                        message = "Mock Fatal Error Message"
                    logger.critical(message)
                    reader = reader.reader
                logger.debug('An error occurred during parsing.', exc_info=error)
                logger.critical('STOPPED PARSING')
                raise error
            return
    FortranParser = MockFortranParser


# --- Helper Mocks ---

def create_mock_reader(linecount=1):
    """Creates a mock reader suitable for error testing."""
    mock_reader = MagicMock()
    mock_reader.linecount = linecount
    mock_reader.reader = MagicMock()  # The next reader in the chain
    mock_reader.format_message.return_value = "Mock Fatal Error Message"
    return mock_reader

# --- Tests ---

def test_parse_already_parsed(log):
    """Tests that parse returns immediately if self.block is not None."""
    reader = MagicMock()
    unit_under_test = FortranParser(reader)
    
    # Manually set the state to 'parsed'
    unit_under_test.block = MagicMock()
    
    unit_under_test.parse()
    
    # Ensure no parsing logic (BeginSource call) was attempted
    # We cannot strictly check if BeginSource was *not* called unless we mock it globally, 
    # but we check that the execution simply completes without raising an error.
    assert unit_under_test.block is not None

def test_parse_successful(log, monkeypatch):
    """Tests successful parsing initiation."""
    reader = MagicMock()
    
    # Mock BeginSource to succeed
    mock_begin_source = MagicMock()
    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', mock_begin_source)
    
    unit_under_test = FortranParser(reader)
    
    unit_under_test.parse()
    
    # Check if BeginSource was called with the parser instance
    mock_begin_source.assert_called_once_with(unit_under_test)
    
    # Check that the block was assigned
    assert unit_under_test.block is not None

def test_parse_keyboard_interrupt(log, monkeypatch):
    """Tests that KeyboardInterrupt is re-raised during parsing."""
    reader = MagicMock()
    
    # Mock BeginSource to raise KeyboardInterrupt
    mock_begin_source = MagicMock()
    mock_begin_source.side_effect = KeyboardInterrupt()
    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', mock_begin_source)
    
    unit_under_test = FortranParser(reader)
    
    with pytest.raises(KeyboardInterrupt):
        unit_under_test.parse()
    
    # Ensure no critical failure logs were generated
    assert len(log.messages['critical']) == 0


def test_parse_runtime_exception_failure_single_step(log, monkeypatch):
    """
    Tests that a general exception during parsing triggers the logging and re-raises.
    (The simplest failure path where the reader chain ends immediately).
    """
    reader = create_mock_reader(linecount=1)
    
    # Mock BeginSource to raise a generic exception
    mock_begin_source = MagicMock()
    mock_begin_source.side_effect = Exception("Parsing Failed")
    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', mock_begin_source)
    
    unit_under_test = FortranParser(reader)
    
    with pytest.raises(Exception) as excinfo:
        unit_under_test.parse()
        
    assert "Parsing Failed" in str(excinfo.value)
    
    # Check logging sequence
    assert log.messages['critical'][0].startswith("Mock Fatal Error Message")
    assert log.messages['debug'][0] == "An error occurred during parsing."
    assert log.messages['critical'][1] == "STOPPED PARSING"
    
    # Ensure the mock reader's format_message was called only once
    reader.format_message.assert_called_once()


def test_parse_runtime_exception_failure_multi_step(log, monkeypatch):
    """
    Tests that the cleanup loop runs multiple times when the reader chain continues
    after the initial parsing error.
    """
    
    # Setup the reader chain: R1 -> R2 -> None
    reader1 = create_mock_reader(linecount=1)
    reader2 = create_mock_reader(linecount=2)
    
    # R1 points to R2, R2 points to None
    reader1.reader = reader2
    reader2.reader = None
    
    unit_under_test = FortranParser(reader1)
    
    # Mock BeginSource to raise a generic exception
    mock_begin_source = MagicMock()
    mock_begin_source.side_effect = RuntimeError("Memory Exhausted")
    monkeypatch.setattr('fparser.one.parsefortran.BeginSource', mock_begin_source)
    
    with pytest.raises(RuntimeError) as excinfo:
        unit_under_test.parse()
        
    assert "Memory Exhausted" in str(excinfo.value)
    
    # We expect the logging loop to run twice (R1 and R2)
    assert len(log.messages['critical']) == 3  # R1 failure, R2 failure, STOPPED PARSING
    
    # Check that format_message was called for R1 and R2
    assert reader1.format_message.call_count == 1
    assert reader2.format_message.call_count == 1
    
    # Check the critical log messages
    assert log.messages['critical'][0].startswith("Mock Fatal Error Message")
    assert log.messages['critical'][1].startswith("Mock Fatal Error Message")
    assert log.messages['critical'][2] == "STOPPED PARSING"
