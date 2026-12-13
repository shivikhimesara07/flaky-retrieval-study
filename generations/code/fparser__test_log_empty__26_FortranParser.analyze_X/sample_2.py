import pytest
import logging
from unittest.mock import Mock

# Assuming AnalyzeError is defined somewhere accessible, 
# we define a placeholder for testing purposes.
class AnalyzeError(Exception):
    pass

# Import the class under test
from fparser.one.parsefortran import FortranParser

# Helper mock for the reader (needed for FortranParser initialization)
class MockReader:
    id = 'test_reader'
    def next(self):
        return ""

def test_analyze_is_already_analyzed(log: pytest.fixture):
    """
    Tests that analyze does nothing if self.is_analyzed is already True.
    """
    # Setup: Create a mock block and parser
    mock_block = Mock()
    parser = FortranParser(MockReader())
    parser.block = mock_block
    parser.is_analyzed = True

    # Execute
    parser.analyze()

    # Assertions
    mock_block.analyze.assert_not_called()
    # Ensure no log messages are generated
    assert log.messages == {}

def test_analyze_when_block_is_none(log: pytest.fixture):
    """
    Tests that analyze logs 'Nothing to analyze.' if self.block is None.
    """
    # Setup: Initialize parser with no block
    parser = FortranParser(MockReader())
    parser.block = None
    parser.is_analyzed = False

    # Execute
    parser.analyze()

    # Assertions
    assert parser.is_analyzed is False
    # Check if the expected log message was generated
    assert 'Nothing to analyze.' in [msg.message for msg in log.messages['info']]

def test_analyze_successful_run(log: pytest.fixture):
    """
    Tests that analyze runs the block analysis and sets is_analyzed to True on success.
    """
    # Setup
    mock_block = Mock()
    parser = FortranParser(MockReader())
    parser.block = mock_block
    parser.is_analyzed = False

    # Execute
    parser.analyze()

    # Assertions
    mock_block.analyze.assert_called_once()
    assert parser.is_analyzed is True
    # Ensure no log messages are generated upon success
    assert log.messages == {}

def test_analyze_handles_analyze_error(log: pytest.fixture):
    """
    Tests that analyze catches AnalyzeError, logs nothing related to failure, 
    and still sets is_analyzed to True.
    """
    # Setup
    mock_block = Mock()
    mock_block.analyze.side_effect = AnalyzeError("Test failure")
    parser = FortranParser(MockReader())
    parser.block = mock_block
    parser.is_analyzed = False

    # Execute
    # The analyze method should handle the exception internally via 'pass'
    parser.analyze()

    # Assertions
    mock_block.analyze.assert_called_once()
    # Crucially, the flag must still be set to True despite the error
    assert parser.is_analyzed is True
    # Ensure no error/warning logs are generated
    assert log.messages['error'] == []

def test_analyze_reentrancy_check(log: pytest.fixture):
    """
    Tests that if analyze is called multiple times, the block analysis is only run once.
    """
    # Setup
    mock_block = Mock()
    parser = FortranParser(MockReader())
    parser.block = mock_block
    parser.is_analyzed = True # Start as analyzed

    # Execute first time
    parser.analyze()
    
    # Execute second time
    parser.analyze()

    # Assertions
    # Only one call should ever happen
    mock_block.analyze.assert_called_once()
