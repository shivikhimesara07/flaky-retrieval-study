import pytest
from unittest.mock import MagicMock
import logging

# Import the class under test
from fparser.one.parsefortran import FortranParser

# Define a mock reader for stability
class MockReader:
    def __init__(self):
        self.id = 'mock_reader'

# Fixture for a clean parser instance
@pytest.fixture
def mock_parser():
    # We must initialize the parser object, even if we manually set state later
    return FortranParser(MockReader())

def test_analyze_is_already_analyzed(mock_parser):
    """
    Test case: If self.is_analyzed is True, analyze should return immediately
    and not call block.analyze().
    """
    mock_parser.is_analyzed = True
    mock_parser.block = MagicMock()

    # Mock the block's analyze method to assert it is NOT called
    mock_parser.block.analyze.reset_mock()

    mock_parser.analyze()

    # Assert that block.analyze() was never called
    mock_parser.block.analyze.assert_not_called()
    assert mock_parser.is_analyzed is True

def test_analyze_nothing_to_analyze(mock_parser, caplog):
    """
    Test case: If self.block is None, analyze should log 'Nothing to analyze.'
    and return, and not attempt to analyze the block.
    """
    # Setup: Ensure is_analyzed is False, but block is None
    mock_parser.is_analyzed = False
    mock_parser.block = None

    # Capture logs
    with caplog.at_level(logging.INFO) as log:
        mock_parser.analyze()

    # Assert logging happened
    assert "Nothing to analyze." in log.messages
    assert mock_parser.is_analyzed is False # State should not change if block is None

def test_analyze_successful_analysis(mock_parser):
    """
    Test case: If self.block is valid and analyze succeeds, 
    self.is_analyzed must be set to True.
    """
    mock_parser.is_analyzed = False
    mock_block = MagicMock()
    mock_parser.block = mock_block

    # Execute analyze
    mock_parser.analyze()

    # Assert that block.analyze() was called exactly once
    mock_block.analyze.assert_called_once()
    # Assert that the state was updated
    assert mock_parser.is_analyzed is True

def test_analyze_handles_analyzeerror(mock_parser):
    """
    Test case: If self.block.analyze() raises AnalyzeError, the parser
    should catch it, ignore it (pass), and still set self.is_analyzed to True.
    """
    mock_parser.is_analyzed = False
    mock_block = MagicMock()
    mock_parser.block = mock_block

    # Configure the mock block to raise AnalyzeError when analyzed
    mock_block.analyze.side_effect = Exception("Simulated AnalyzeError")

    # We must manually simulate the AnalyzeError
    # Note: In a real project, we would import AnalyzeError, but since the
    # snippet provided does not show the import path for AnalyzeError, we use a generic Exception
    # and assume the structure handles it like the original code does.
    # For robust testing, we should use the actual AnalyzeError from the project structure.
    
    # Let's assume AnalyzeError is available for type hinting/checking.
    from fparser.common.utils import AnalyzeError 
    mock_block.analyze.side_effect = AnalyzeError

    # Execute analyze
    mock_parser.analyze()

    # Assert that block.analyze() was called
    mock_block.analyze.assert_called_once()
    # Assert that the state was updated even after the exception
    assert mock_parser.is_analyzed is True

def test_analyze_precondition_state_before_block_is_set(mock_parser):
    """
    Test case: Ensure initial state (is_analyzed=False, block=None) behaves as expected
    (this is largely covered by test_analyze_nothing_to_analyze, but checks the default path).
    """
    # The constructor sets block=None and is_analyzed=False by default.
    assert mock_parser.is_analyzed is False
    assert mock_parser.block is None
    
    # Check that calling analyze immediately does nothing harmful
    mock_parser.analyze()
    
    # If block was None, nothing should have been called on a (non-existent) block
    # and the state should remain unchanged (is_analyzed=False)
    pass
