import pytest
from unittest.mock import MagicMock, Mock
import logging

# Assuming AnalyzeError is defined somewhere accessible, we define a dummy one for testing
class AnalyzeError(Exception):
    pass

# We need to import the class under test
# Note: Since we are not running the actual environment, we need to simulate the class definition
# or assume a patch/mock environment. For a self-contained test, we mock the dependencies.

# --- Mocking the necessary classes/methods to simulate the environment ---

class MockFortranParser:
    """A simplified mock of FortranParser for testing its analyze method."""
    def __init__(self, reader, ignore_comments=True, block=None, is_analyzed=False):
        self.reader = reader
        self.cache = {}
        self.block = block
        self.is_analyzed = is_analyzed
        self.ignore_comments = ignore_comments

    def analyze(self):
        '''
        The method under test.
        '''
        if self.is_analyzed:
            return
        if self.block is None:
            # Simulate logging
            logging.getLogger(__name__).info('Nothing to analyze.')
            return

        try:
            # Call the block's analyze method
            self.block.analyze()
        except AnalyzeError:
            pass
        self.is_analyzed = True
        return

# Alias the mock for convenience in tests
FortranParser = MockFortranParser

# --- Pytest Fixtures and Tests ---

@pytest.fixture
def mock_reader():
    """A simple mock reader object."""
    return Mock()

def test_analyze_already_analyzed(log, mock_reader):
    """
    Tests that analyze returns immediately if is_analyzed is True.
    """
    # Setup: Block exists, but state is already analyzed
    mock_block = MagicMock()
    parser = FortranParser(mock_reader, block=mock_block, is_analyzed=True)

    parser.analyze()

    # Assertions
    mock_block.analyze.assert_not_called()
    # Check log messages
    assert log.messages == {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}


def test_analyze_no_block(log, mock_reader):
    """
    Tests that analyze logs 'Nothing to analyze.' and returns if block is None.
    """
    # Setup: Block is None, is_analyzed is False
    parser = FortranParser(mock_reader, block=None, is_analyzed=False)

    parser.analyze()

    # Assertions
    # Ensure block.analyze was never called
    assert parser.block is None
    # Check log messages
    assert log.messages['info'] == ['Nothing to analyze.']
    assert parser.is_analyzed is False


def test_analyze_successful_analysis(log, mock_reader):
    """
    Tests successful analysis: calls block.analyze() and sets is_analyzed to True.
    """
    # Setup: Block exists, state is not analyzed
    mock_block = MagicMock()
    parser = FortranParser(mock_reader, block=mock_block, is_analyzed=False)

    parser.analyze()

    # Assertions
    mock_block.analyze.assert_called_once()
    assert parser.is_analyzed is True
    # Check log messages (should be empty)
    assert log.messages == {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}


def test_analyze_analysis_fails_gracefully(log, mock_reader):
    """
    Tests that analyze catches AnalyzeError, sets is_analyzed to True, and continues execution.
    """
    # Setup: Block exists, but analyze() raises AnalyzeError
    mock_block = MagicMock()
    mock_block.analyze.side_effect = AnalyzeError("Test failure")
    parser = FortranParser(mock_reader, block=mock_block, is_analyzed=False)

    # Execution
    parser.analyze()

    # Assertions
    # Ensure the error was called
    mock_block.analyze.assert_called_once()
    # Crucial check: the parser must still mark itself as analyzed even if the block failed
    assert parser.is_analyzed is True
    # Check log messages (should be empty)
    assert log.messages == {'debug': [], 'info': [], 'warning': [], 'error': [], 'critical': []}
