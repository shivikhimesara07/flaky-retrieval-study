import pytest
from unittest.mock import MagicMock
import logging
import fparser.one.parsefortran
from fparser.common.errors import AnalyzeError # Assuming AnalyzeError is defined in common.errors

# Helper function to create a parser instance with controlled state
def setup_parser(block, is_analyzed):
    """Initializes FortranParser for testing by manually setting state."""
    parser = fparser.one.parsefortran.FortranParser(MagicMock(), ignore_comments=False)
    parser.block = block
    parser.is_analyzed = is_analyzed
    return parser

def test_analyze_is_already_analyzed(log):
    '''
    Tests that if the parser is already analyzed, analyze() returns immediately
    without performing actions.
    '''
    # Setup: block is irrelevant, as we expect early exit
    mock_block = MagicMock()
    unit_under_test = setup_parser(mock_block, True)

    unit_under_test.analyze()

    # Assertions
    mock_block.analyze.assert_not_called()
    assert log.messages == {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}

def test_analyze_no_block(log):
    '''
    Tests that if the parser has no block set, it logs a message and returns.
    '''
    # Setup: block is None
    unit_under_test = setup_parser(None, False)

    unit_under_test.analyze()

    # Assertions
    assert log.messages['info'] == ['Nothing to analyze.']

def test_analyze_successful_execution(mock_block, log):
    '''
    Tests that analyze() calls block.analyze() and sets is_analyzed to True
    when successful.
    '''
    # Setup: block is available, is_analyzed is False
    unit_under_test = setup_parser(mock_block, False)

    # Execution
    unit_under_test.analyze()

    # Assertions
    mock_block.analyze.assert_called_once()
    assert unit_under_test.is_analyzed is True
    assert log.messages == {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}

def test_analyze_handles_analysis_error(mock_block, log):
    '''
    Tests that if block.analyze() raises AnalyzeError, it is caught and
    the parser still sets is_analyzed to True.
    '''
    # Setup: make mock_block raise the error
    mock_block.analyze.side_effect = AnalyzeError("Simulated Analysis Failure")
    unit_under_test = setup_parser(mock_block, False)

    # Execution (The exception should be caught internally)
    unit_under_test.analyze()

    # Assertions
    mock_block.analyze.assert_called_once()
    # Crucial check: even if an error occurs, the parser marks itself as analyzed
    assert unit_under_test.is_analyzed is True
    # Check that no log messages related to the error were explicitly generated (as they are caught silently)
    assert log.messages == {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}

# Fixture to provide a mock block object
@pytest.fixture
def mock_block():
    return MagicMock()
