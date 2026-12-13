import pytest
import logging
from unittest.mock import Mock, patch, MagicMock

# Assuming these imports are available in the test environment
from fparser.one.parsefortran import FortranParser
# We need a mock/stub for BeginSource since its definition isn't provided
# We will patch it globally in the tests.

# Setup fixtures for a basic mock reader
@pytest.fixture
def mock_reader():
    """Provides a mock reader capable of simulating the internal structure
    required by FortranParser for error handling."""
    reader = Mock()
    # Mock required attributes for the error handling loop
    reader.reader = Mock()
    reader.linecount = 1
    reader.id = 'test_id'
    
    # Mock format_message (it's used repeatedly in the error handler)
    reader.format_message = MagicMock(return_value="Mock error message")
    
    return reader


def test_parse_success_first_run(mock_reader):
    """
    Tests that parsing succeeds when self.block is None.
    """
    # Mock BeginSource to return a successful mock block
    MockBeginSource = MagicMock(return_value=Mock(name='MockBlock'))
    with patch('fparser.one.parsefortran.BeginSource', MockBeginSource):
        unit_under_test = FortranParser(mock_reader)
        
        # Initial state: self.block is None
        assert unit_under_test.block is None
        
        unit_under_test.parse()
        
        # Assertions
        MockBeginSource.assert_called_once_with(unit_under_test)
        assert unit_under_test.block is not None
        assert unit_under_test.is_analyzed is False # State remains unchanged by the block itself

def test_parse_skipped_if_already_parsed(mock_reader):
    """
    Tests that parse returns immediately if self.block is not None (cache hit).
    """
    # Set the block state manually to simulate a successful run
    unit_under_test = FortranParser(mock_reader)
    unit_under_test.block = Mock()
    unit_under_test.is_analyzed = True
    
    # Mock BeginSource to ensure it is never called
    with patch('fparser.one.parsefortran.BeginSource') as MockBeginSource:
        result = unit_under_test.parse()
        
        # Assertions
        MockBeginSource.assert_not_called()
        assert result is None


def test_parse_handles_keyboard_interrupt(mock_reader):
    """
    Tests that KeyboardInterrupt is correctly re-raised.
    """
    # Mock BeginSource to raise KeyboardInterrupt
    MockBeginSource = MagicMock(side_effect=KeyboardInterrupt)
    with patch('fparser.one.parsefortran.BeginSource', MockBeginSource):
        unit_under_test = FortranParser(mock_reader)
        
        with pytest.raises(KeyboardInterrupt):
            unit_under_test.parse()


def test_parse_handles_general_exception_and_logs_error(mock_reader, log):
    """
    Tests the full error handling path: BeginSource fails, logs fatal errors,
    and re-raises the original exception.
    """
    error_exception = Exception("Parsing failed due to bad syntax")

    # 1. Setup the mock readers chain for the error loop:
    # reader (original) -> reader.reader (Loop 1) -> reader.reader.reader (Loop 2) -> None
    
    # Mock the second reader
    mock_reader_2 = mock_reader.__class__
    mock_reader_2.reader = Mock()
    mock_reader_2.linecount = 2
    mock_reader_2.format_message = MagicMock(return_value="Error on line 2")
    
    # Mock the third reader (None is returned by its reader, stopping the loop)
    mock_reader_3 = Mock()
    mock_reader_3.reader = None
    
    # Set the chain: original reader -> reader 2 -> reader 3
    mock_reader.reader = mock_reader_2
    mock_reader_2.reader = mock_reader_3

    # 2. Mock BeginSource to raise the exception
    MockBeginSource = MagicMock(side_effect=error_exception)
    with patch('fparser.one.parsefortran.BeginSource', MockBeginSource):
        unit_under_test = FortranParser(mock_reader)
        
        # 3. Execute and assert exception re-raising
        with pytest.raises(Exception) as excinfo:
            unit_under_test.parse()

        # 4. Assertions on logging
        log_messages = log.messages
        
        # Check the fatal error messages logged during the loop
        assert len(log_messages['critical']) == 3 # 2 iteration errors + 1 STOPPED PARSING
        
        # Check the initial loop iteration logs
        assert log_messages['critical'][0].startswith("FATAL ERROR")
        assert log_messages['critical'][0].startswith("while processing line")
        
        # Check the final termination log
        assert log_messages['critical'][2] == 'STOPPED PARSING'
        
        # Check the debug log detailing the internal error
        assert len(log_messages['debug']) == 1
        assert log_messages['debug'][0].startswith('An error occurred during parsing.')
        
        # Check the re-raised exception
        assert str(excinfo.value) == "Parsing failed due to bad syntax"
        
        # Ensure the block was not successfully set
        assert unit_under_test.block is None
