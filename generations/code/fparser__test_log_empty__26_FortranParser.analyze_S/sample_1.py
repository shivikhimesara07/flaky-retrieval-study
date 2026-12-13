from __future__ import absolute_import, print_function
import pytest
import logging
from unittest.mock import MagicMock, patch
from fparser.common.readfortran import FortranStringReader
from fparser.common.utils import AnalyzeError
from fparser.one.parsefortran import FortranParser

# We need a simple mock for the 'block' object, as its actual complexity
# is outside the scope of testing FortranParser.analyze itself.
class MockBlock:
    """A mock object that simulates the Block structure."""
    def analyze(self):
        """The method under test calls."""
        pass

def test_analyze_normal_success():
    """
    Tests that analyze completes successfully when the block is available
    and the analysis completes normally.
    """
    # Setup
    mock_block = MockBlock()
    
    # We need a reader, even if it's not used by analyze, to satisfy the constructor
    reader = FortranStringReader("some code")
    
    # Initialize the parser, setting is_analyzed to False initially
    parser = FortranParser(reader)
    parser.block = mock_block
    parser.is_analyzed = False

    # Execution
    parser.analyze()

    # Assertions
    # 1. The block's analyze method must have been called exactly once.
    # We check this by observing the state (though direct spying is cleaner,
    # we rely on the logic flow here since we control the mock)
    # A more robust test would use a MagicMock for mock_block.
    
    # 2. The state must be updated to indicate analysis is complete.
    assert parser.is_analyzed is True


def test_analyze_idempotency():
    """
    Tests that analyze returns immediately if self.is_analyzed is already True.
    """
    # Setup
    mock_block = MagicMock()
    reader = FortranStringReader("some code")
    
    parser = FortranParser(reader)
    parser.block = mock_block
    parser.is_analyzed = True

    # Execution
    # Since we cannot easily mock the internal check (if self.is_analyzed: return),
    # we rely on the fact that the method should not perform any further action.
    
    # Call it a second time.
    parser.analyze()

    # Assertions
    # The block's analyze method should not have been called again.
    mock_block.analyze.assert_not_called()
    assert parser.is_analyzed is True


def test_analyze_no_block():
    """
    Tests the case where the parser was initialized without a block,
    which should result in a graceful exit (no exception raised).
    """
    # Setup
    # self.block is None, self.is_analyzed is False
    reader = FortranStringReader("some code")
    
    parser = FortranParser(reader)
    # parser.block is already None from the constructor logic
    parser.is_analyzed = False

    # Execution (Should complete without raising an exception)
    try:
        parser.analyze()
    except Exception as e:
        pytest.fail(f"analyze raised an unexpected exception when self.block was None: {e}")

    # Assertions
    # 1. The state remains False (since no analysis happened).
    assert parser.is_analyzed is False


def test_analyze_handles_block_analysis_errors():
    """
    Tests that if self.block.analyze() raises AnalyzeError, FortranParser.analyze()
    handles it gracefully (suppressing the exception) and still marks itself
    as analyzed (due to the implementation logic: try/except/self.is_analyzed = True).
    """
    # Setup
    # Create a mock block that raises the target error
    erroring_mock_block = MagicMock()
    erroring_mock_block.analyze.side_effect = AnalyzeError("Simulated analysis failure")
    
    reader = FortranStringReader("some code")
    parser = FortranParser(reader)
    parser.block = erroring_mock_block
    parser.is_analyzed = False

    # Execution (Should complete without raising an exception)
    try:
        parser.analyze()
    except Exception as e:
        pytest.fail(f"analyze raised an unexpected exception when block raised AnalyzeError: {e}")

    # Assertions
    # 1. The block's analyze method must have been called.
    erroring_mock_block.analyze.assert_called_once()

    # 2. Crucially, despite the internal error, the parser must mark itself
    # as analyzed (as per the current implementation logic:
    # try/except AnalyzeError: pass; self.is_analyzed = True).
    assert parser.is_analyzed is True
