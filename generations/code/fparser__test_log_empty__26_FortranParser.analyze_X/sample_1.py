import pytest
from unittest.mock import MagicMock
import logging

# Assuming fparser.one.parsefortran is available in the testing environment
# We must mock AnalyzeError since it's likely defined elsewhere but used here.
class AnalyzeError(Exception):
    pass

# Import the class under test
from fparser.one.parsefortran import FortranParser

# We need a dummy reader for initialization
class MockReader:
    id = 'test_reader'

@pytest.fixture
def mock_block():
    """Fixture for a mock block object."""
    return MagicMock()

@pytest.fixture
def parser(mock_block):
    """Fixture for a standard FortranParser initialized with a block."""
    parser_instance = FortranParser(MockReader())
    parser_instance.block = mock_block
    parser_instance.is_analyzed = False
    return parser_instance

def test_analyze_already_analyzed(parser):
    """
    Tests that analyze returns immediately if self.is_analyzed is True.
    """
    parser.is_analyzed = True
    parser.analyze()
    # Ensure the block's analyze method was never called
    parser.block.analyze.assert_not_called()
    assert parser.is_analyzed is True

def test_analyze_no_block(log):
    """
    Tests that analyze logs a message and returns if self.block is None.
    """
    parser = FortranParser(MockReader())
    # Ensure block is None (default state)
    assert parser.block is None
    
    parser.analyze()

    # Check the log message
    assert log.messages['info'] == ['Nothing to analyze.']
    # Ensure is_analyzed remains False
    assert parser.is_analyzed is False

def test_analyze_successful(parser, mock_block):
    """
    Tests successful analysis: calls block.analyze() and sets is_analyzed to True.
    """
    parser.analyze()

    # Verify block.analyze was called
    mock_block.analyze.assert_called_once()
    # Verify state change
    assert parser.is_analyzed is True

def test_analyze_with_analyze_error(parser, mock_block):
    """
    Tests that analysis continues and sets is_analyzed to True even if block.analyze() raises AnalyzeError.
    """
    # Configure the mock block to raise AnalyzeError
    mock_block.analyze.side_effect = AnalyzeError("Analysis failed!")

    parser.analyze()

    # Verify block.analyze was called
    mock_block.analyze.assert_called_once()
    # Verify state change (since the error is caught)
    assert parser.is_analyzed is True
