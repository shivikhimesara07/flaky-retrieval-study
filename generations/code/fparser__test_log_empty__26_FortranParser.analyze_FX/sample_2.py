import pytest
from unittest.mock import MagicMock
from fparser.one.parsefortran import FortranParser

# Define a mock AnalyzeError for testing purposes if it's not easily importable
class AnalyzeError(Exception):
    pass

@pytest.fixture
def parser_instance():
    """Fixture providing a base FortranParser instance with controlled state."""
    parser = FortranParser(MagicMock(id='test_id'))
    parser.block = None
    parser.is_analyzed = False
    parser.cache = {} # Ensure cache is clean for isolated tests
    return parser

def test_analyze_already_analyzed(parser_instance):
    """
    Tests that analyze returns immediately if is_analyzed is already True.
    """
    parser_instance.is_analyzed = True
    # We don't need to assert anything specific on the side effects, just that it doesn't crash/re-analyze.
    parser_instance.analyze()
    # Assertions implicitly pass if no exceptions are raised.

def test_analyze_nothing_to_analyze(parser_instance, log):
    """
    Tests that if self.block is None, a log message is emitted and the function returns.
    """
    parser_instance.block = None
    parser_instance.analyze()
    assert log.messages == {'debug': [],
                            'info': ['Nothing to analyze.'],
                            'warning': [],
                            'error': [],
                            'critical': []}
    assert parser_instance.is_analyzed is False

def test_analyze_successful(parser_instance, mocker):
    """
    Tests successful analysis scenario.
    """
    mock_block = MagicMock()
    parser_instance.block = mock_block
    
    # Mock the analyze method to ensure it doesn't fail
    mock_block.analyze.return_value = None

    parser_instance.analyze()
    
    # Assert that the block's analyze method was called
    mock_block.analyze.assert_called_once()
    # Assert that the state was updated
    assert parser_instance.is_analyzed is True

def test_analyze_failure_caught(parser_instance, mocker):
    """
    Tests that if block.analyze() raises AnalyzeError, it is caught, 
    and is_analyzed is still set to True.
    """
    mock_block = MagicMock()
    parser_instance.block = mock_block
    
    # Configure the mock to raise AnalyzeError
    mock_block.analyze.side_effect = AnalyzeError("Analysis failed")

    parser_instance.analyze()
    
    # Assert that the block's analyze method was called
    mock_block.analyze.assert_called_once()
    # Assert that despite the error, the state was updated (the try/except block handles this)
    assert parser_instance.is_analyzed is True

def test_analyze_with_already_analyzed_state(parser_instance, mocker):
    """
    Tests that the analysis is skipped if is_analyzed is already True, 
    even if a block is present.
    """
    mock_block = MagicMock()
    parser_instance.block = mock_block
    parser_instance.is_analyzed = True

    parser_instance.analyze()

    # Assert that block.analyze() was never called
    mock_block.analyze.assert_not_called()
