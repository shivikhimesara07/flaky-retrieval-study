import pytest
import logging
from unittest.mock import Mock
from fparser.one.parsefortran import FortranParser

# Define a placeholder for the exception used in the function under test
# Assuming it resides in the same module or a related common module.
class AnalyzeError(Exception):
    pass

# Helper function to create a basic parser instance for testing
def setup_parser(block=None, is_analyzed=False):
    """Creates a FortranParser instance with controlled internal state."""
    parser = FortranParser(Mock())
    parser.block = block
    parser.is_analyzed = is_analyzed
    return parser

@pytest.fixture
def mock_block():
    """Fixture for a mock Block object."""
    return Mock()

def test_analyze_when_already_analyzed(mock_block):
    """
    Tests that analyze() returns immediately if is_analyzed is already True.
    """
    # Setup: already analyzed
    parser = setup_parser(block=mock_block, is_analyzed=True)

    # Execution
    parser.analyze()

    # Assertion: block.analyze() should never have been called
    mock_block.analyze.assert_not_called()
    assert parser.is_analyzed is True

def test_analyze_when_block_is_none(log):
    """
    Tests that analyze() logs a message and returns if self.block is None.
    """
    # Setup: no block
    parser = setup_parser(block=None, is_analyzed=False)

    # Execution
    parser.analyze()

    # Assertion: check logging
    assert log.messages == {'debug': [],
                            'info': ['Nothing to analyze.'],
                            'warning': [],
                            'error': [],
                            'critical': []}
    # Assertion: is_analyzed should remain False
    assert parser.is_analyzed is False

def test_analyze_successful_run(mock_block):
    """
    Tests that analyze() calls block.analyze() and sets is_analyzed to True upon success.
    """
    # Setup: block exists, not analyzed
    parser = setup_parser(block=mock_block, is_analyzed=False)

    # Execution
    parser.analyze()

    # Assertion: block.analyze() must have been called
    mock_block.analyze.assert_called_once()
    # Assertion: state must be updated
    assert parser.is_analyzed is True

def test_analyze_handles_analyzeerror(mock_block):
    """
    Tests that analyze() catches AnalyzeError, passes, and still sets is_analyzed to True.
    """
    # Setup: block exists, configured to raise an error
    mock_block.analyze.side_effect = AnalyzeError("Test failure")
    parser = setup_parser(block=mock_block, is_analyzed=False)

    # Execution
    parser.analyze()

    # Assertion: block.analyze() must have been attempted
    mock_block.analyze.assert_called_once()
    # Assertion: Due to the try/except block followed by self.is_analyzed = True,
    # the flag must still be set, even if analysis failed.
    assert parser.is_analyzed is True

def test_analyze_never_runs_if_cache_is_used(mock_block):
    """
    Tests that analyze() behaves as if already analyzed if the parser was loaded from cache.
    (This tests the implicit state set by __init__ in the context of analyze()).
    """
    # Setup: Pretend the parser was loaded from cache, thus is_analyzed = True
    parser = setup_parser(block=mock_block, is_analyzed=True)

    # Execution
    parser.analyze()

    # Assertion: block.analyze() should not run
    mock_block.analyze.assert_not_called()
