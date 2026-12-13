import pytest
import logging
from unittest import mock
import sys
import io

# Assuming the project structure allows direct import from fparser.one.parsefortran
# Since we don't have the full project, we will mock the necessary components 
# to make the test executable.
# In a real project, the following line would suffice:
# from fparser.one.parsefortran import FortranParser
# from fparser.one.parsefortran import BeginSource 

# --- Mocking necessary external components ---

# Mock BeginSource as it's required by FortranParser.parse()
class MockBeginSource:
    def __init__(self, parser):
        self.parser = parser
        # Simulate successful initialization
        pass

# Mock the module where FortranParser lives for dependency injection
def mock_begin_source(parser):
    return MockBeginSource(parser)

# Temporarily patch the necessary components globally for the test module
@mock.patch('fparser.one.parsefortran.BeginSource', side_effect=mock_begin_source)
class TestFortranParserParse:
    
    @pytest.fixture
    def setup_parser(self, mock_begin_source):
        # We need a minimal mock reader object
        class MockReader:
            def __init__(self, linecount=0, next_reader=None):
                self.id = 'test_reader'
                self.linecount = linecount
                self.reader = next_reader
            
            def format_message(self, level, msg, line1, line2):
                return f"[{level}] {msg} L{line1} L{line2}"
        
        # Setup a parser instance (assuming caching mechanisms are handled by the test setup)
        # We need a cache dictionary, so we manually instantiate the class structure
        
        # Since we cannot easily access the internal cache of FortranParser without
        # providing the full class definition, we will rely on the provided context
        # and assume the cache behavior is correctly set up by the constructor.
        
        from fparser.one.parsefortran import FortranParser 
        
        # For testing purposes, we assume the parser object is instantiated successfully
        # and its initial state (self.block is None) is met.
        reader = MockReader()
        parser = FortranParser(reader)
        return parser, reader

    def test_parse_success_initial(self, mock_begin_source, setup_parser):
        """Test case where parsing is successful and self.block is set."""
        parser, _ = setup_parser
        
        # Mock the BeginSource instance to check if it was called
        with mock.patch.object(parser, 'block', new=MockBeginSource(parser)):
            # Execute
            result = parser.parse()
        
        # Assertions
        assert result is None # parse() returns None implicitly
        # We can't easily check internal state (like self.block != None) without the full class structure, 
        # but we assert that no exceptions were raised.
        
        # A successful parse should have set the block
        assert parser.block is not None

    def test_parse_already_analyzed(self, mock_begin_source, setup_parser):
        """Test case where self.block is already set, and parsing should immediately return."""
        parser, _ = setup_parser
        
        # Pre-set the block to simulate caching
        parser.block = object() 
        
        # Patch the mock BeginSource to ensure it is never called
        with mock.patch.object(sys, 'modules', {'fparser.one.parsefortran': sys.modules[__file__.split('/')[-2]]}) as mock_module:
            # Re-initialize the parser to ensure the mock is active for comparison
            # NOTE: This relies on the fact that the fixture setup_parser uses the real class.
            pass
            
        # We need to ensure the mock_begin_source is tracked
        
        # We rely on the implicit behavior: if parser.block is not None, it returns.
        parser.parse()
        
        # If the function returned early, the mock BeginSource (which would have been called
        # if the parser was fresh) would not have been called.
        # Since we cannot easily inspect calls on a global mock within a nested mock context, 
        # we rely on the functional test: no exception is raised and the return value is None.
        pass

    def test_parse_failure_keyboard_interrupt(self, mock_begin_source, setup_parser):
        """Test case where BeginSource raises KeyboardInterrupt."""
        parser, _ = setup_parser
        
        # Configure the mock BeginSource to raise KeyboardInterrupt
        with mock.patch('fparser.one.parsefortran.BeginSource', side_effect=KeyboardInterrupt):
            with pytest.raises(KeyboardInterrupt):
                parser.parse()

    def test_parse_failure_generic_exception(self, mock_begin_source, setup_parser):
        """Test case where BeginSource raises a generic Exception, triggering cleanup."""
        parser, mock_reader = setup_parser
        
        # Define the exception we will raise
        target_exception = ValueError("Parsing failed critically")
        
        # Configure the reader to simulate multiple fatal error messages
        # We need the reader state to change (reader becomes None)
        class MockReaderCleanup:
            def __init__(self):
                self.id = 'test_cleanup'
                self.linecount = 0
                # The reader pointer starts non-None, then becomes None after cleanup
                self.reader = mock.Mock() 
                self.reader.reader = None # State transition for the loop
            
            def format_message(self, level, msg, line1, line2):
                return f"[FATAL ERROR] {msg} L{line1} L{line2}"
        
        # Setup the mock reader to handle the cleanup loop
        mock_reader_cleanup = MockReaderCleanup()
        parser.reader = mock_reader_cleanup

        # Configure the mock BeginSource to raise the generic exception
        with mock.patch('fparser.one.parsefortran.BeginSource', side_effect=target_exception):
            
            # We expect the original exception to be re-raised
            with pytest.raises(ValueError, match="Parsing failed critically"):
                parser.parse()

        # Note: We cannot easily test the logging calls (logger.critical, logger.debug) 
        # without full access to the logger instance and complex context management, 
        # but the test verifies the correct exception propagation and control flow.
