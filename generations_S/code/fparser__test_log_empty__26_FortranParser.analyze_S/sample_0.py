from __future__ import absolute_import, print_function
import pytest
import logging
from unittest.mock import Mock, MagicMock

# Assuming the necessary imports are available in the test environment
# We need to mock internal components since we are testing the wrapper class
from fparser.one.parsefortran import FortranParser
from fparser.common.readfortran import FortranStringReader
from fparser.common.utils import AnalyzeError

# --- Fixtures ---

@pytest.fixture
def mock_block():
    """Provides a mock Block object."""
    return Mock()

@pytest.fixture
def setup_parser_ready(mock_block):
    """
    Sets up a FortranParser instance that is initialized and has a block.
    """
    # We need a minimal reader setup to satisfy the constructor
    mock_reader = MagicMock(spec=FortranStringReader)
    
    # Manually set up the parser state to simulate a successful construction
    parser = FortranParser(mock_reader)
    
    # Manually inject the block so we can control it
    parser.block = mock_block
    parser.is_analyzed = False
    
    return parser

@pytest.fixture
def setup_parser_empty():
    """
    Sets up a FortranParser instance where the block is None.
    """
    mock_reader = Mock()
    parser = FortranParser(mock_reader)
    parser.block = None
    parser.is_analyzed = False
    return parser

# --- Tests ---

def test_analyze_success_path(setup_parser_ready, mock_block):
    """
    Test that analyze successfully calls block.analyze() and sets is_analyzed to True.
    """
    parser = setup_parser_ready
    
    # Ensure the block's analyze method is mockable
    mock_block.analyze.reset_mock()
    
    parser.analyze()
    
    # Assertions
    mock_block.analyze.assert_called_once()
    assert parser.is_analyzed is True

def test_analyze_idempotency(setup_parser_ready, mock_block):
    """
    Test that analyze does nothing if self.is_analyzed is already True.
    """
    parser = setup_parser_ready
    
    # First run: set state to analyzed
    parser.is_analyzed = True
    
    # Reset the mock call count before the second run
    mock_block.analyze.reset_mock()
    
    # Second run
    parser.analyze()
    
    # Assertions
    # The block's analyze method should never be called again
    mock_block.analyze.assert_not_called()
    assert parser.is_analyzed is True

def test_analyze_when_block_is_none(setup_parser_empty, capsys):
    """
    Test the case where the parser was constructed but has no block content.
    It should handle this gracefully without raising an exception.
    """
    parser = setup_parser_empty
    
    # We check the logging behavior for this edge case
    parser.analyze()
    
    # Check if the expected message was logged (logging.info('Nothing to analyze.'))
    captured = capsys.readouterr()
    assert "Nothing to analyze." in captured.out

    # Ensure state remains unchanged (is_analyzed remains False)
    assert parser.is_analyzed is False

def test_analyze_handles_analyze_error(setup_parser_ready, mock_block):
    """
    Test that if block.analyze() raises an AnalyzeError, it is caught, 
    and is_analyzed is still set to True (indicating the attempt was made).
    """
    parser = setup_parser_ready
    
    # Configure the mock block to raise the specific error
    mock_block.analyze.side_effect = AnalyzeError("Analysis failed somewhere.")
    
    # Run analyze
    try:
        parser.analyze()
    except AnalyzeError:
        # This should NOT happen, as analyze() catches it
        pytest.fail("AnalyzeError was not caught by FortranParser.analyze()")

    # Assertions
    mock_block.analyze.assert_called_once()
    # Crucially, is_analyzed must be set to True regardless of the internal error
    assert parser.is_analyzed is True
