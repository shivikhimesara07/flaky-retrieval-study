import pytest
import unittest.mock as mock
import logging
import sys
from typing import Any

# Assume the project structure allows direct imports:
from fparser.one.parsefortran import FortranParser
# We need a mock for the dependency BeginSource
# Since we are writing tests for the behavior of FortranParser, we mock it.

# --- Helper Mocks and Fixtures ---

@pytest.fixture
def mock_reader():
    """Fixture providing a mock reader object."""
    reader = mock.MagicMock()
    reader.id = 'test_reader'
    reader.linecount = 10
    reader.reader = None  # Needed for the fatal error loop condition
    return reader

@pytest.fixture
def mock_begin_source(monkeypatch):
    """Fixture to patch BeginSource to control its behavior."""
    # We need to patch the class where BeginSource is defined/used, 
    # which is implicitly fparser.one.parsefortran
    def mock_begin_source_cls(self, *args, **kwargs):
        pass
    
    # This assumes BeginSource is defined in the same module as FortranParser
    from fparser.one.parsefortran import BeginSource
    mock.patch('fparser.one.parsefortran.BeginSource', mock_begin_source_cls).start()
    yield

@pytest.fixture
def setup_parser(mock_reader, mock_begin_source):
    """Sets up a clean FortranParser instance."""
    parser = FortranParser(mock_reader)
    # Ensure the parser is initially in an unanalyzed state (block=None)
    parser.block = None
    return parser

# --- Test Cases ---

def test_parse_success(setup_parser, mock_begin_source, mock_reader):
    """
    Tests that parse completes successfully when BeginSource succeeds.
    """
    parser = setup_parser
    
    # We need a mock for BeginSource to return something, otherwise the assignment
    # self.block = BeginSource(self) will fail if we don't mock it.
    mock_block = mock.Mock()
    
    # Re-patching to ensure BeginSource returns a mockable object
    with mock.patch('fparser.one.parsefortran.BeginSource', return_value=mock_block) as MockBeginSource:
        
        result = parser.parse()
        
        # Assertions
        assert result is None
        assert parser.block is mock_block
        MockBeginSource.assert_called_once()


def test_parse_early_exit_when_analyzed(setup_parser):
    """
    Tests that parse returns immediately if self.block is already set.
    """
    parser = setup_parser
    # Simulate a state where parsing has already occurred
    parser.block = mock.Mock()
    
    # Ensure BeginSource is never called
    with mock.patch('fparser.one.parsefortran.BeginSource') as MockBeginSource:
        result = parser.parse()
        
        assert result is None
        # The parsing method should exit before calling BeginSource again
        MockBeginSource.assert_not_called()


def test_parse_handles_generic_exception(setup_parser, mock_reader, capsys):
    """
    Tests the critical error handling path when BeginSource raises a standard Exception.
    """
    parser = setup_parser
    
    # 1. Set up the failure scenario
    exception_instance = Exception("Simulated parsing error")
    
    # We need to mock BeginSource to raise the exception
    with mock.patch('fparser.one.parsefortran.BeginSource', 
                     side_effect=exception_instance) as MockBeginSource:
        
        # 2. Execute and capture the expected exception
        with pytest.raises(Exception) as excinfo:
            parser.parse()
        
        # 3. Assert the exception was re-raised
        assert excinfo.value is exception_instance
        
        # 4. Check logging (Requires capturing logs, mimicking the existing test style)
        # Since we cannot rely on a global 'log' fixture here, we manually check the console output
        # or mock the logger, which is the robust way. Let's mock the logger.
        
        with mock.patch('fparser.one.parsefortran.logging.getLogger') as mock_logger:
            # Rerunning the setup to capture logs
            parser = FortranParser(mock_reader)
            with pytest.raises(Exception):
                 # Re-run the call to ensure the logger is active
                 with mock.patch('fparser.one.parsefortran.BeginSource', 
                                side_effect=exception_instance):
                     parser.parse()

            log = mock_logger.return_value
            
            # Check the sequence of FATAL errors (which relies on reader.format_message)
            # The reader is looped through until reader.reader is None
            
            # Check the critical messages
            call_args_critical = [call[0][0] for call in log.critical.call_args_list]
            
            # We expect at least two critical logs: the FATAL error and 'STOPPED PARSING'
            assert any(c.startswith('FATAL ERROR') for c in call_args_critical)
            assert 'STOPPED PARSING' in call_args_critical
            
            # Check the debug message
            log.debug.assert_called_with('An error occurred during parsing.', exc_info=exception_instance)


def test_parse_handles_keyboard_interrupt(setup_parser, mock_reader):
    """
    Tests that KeyboardInterrupt is re-raised without the fatal error logging sequence.
    """
    parser = setup_parser
    
    # Set up the failure scenario
    interrupt_instance = KeyboardInterrupt
    
    # We need to mock BeginSource to raise the exception
    with mock.patch('fparser.one.parsefortran.BeginSource', 
                     side_effect=interrupt_instance) as MockBeginSource:
        
        # Execute and capture the expected exception
        with pytest.raises(KeyboardInterrupt):
            parser.parse()

        # Assert that the critical logging functions were never called
        # (This is the specific requirement for KeyboardInterrupt handling)
        with mock.patch('fparser.one.parsefortran.logging.getLogger') as mock_logger:
            parser = FortranParser(mock_reader)
            with pytest.raises(KeyboardInterrupt):
                 with mock.patch('fparser.one.parsefortran.BeginSource', 
                                side_effect=interrupt_instance):
                     parser.parse()

            log = mock_logger.return_value
            
            # Ensure no FATAL or STOPPED PARSING logs occurred
            assert log.critical.call_count == 0
            assert log.debug.call_count == 0
