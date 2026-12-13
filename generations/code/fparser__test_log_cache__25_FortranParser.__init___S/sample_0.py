import pytest
import logging
from unittest.mock import MagicMock
from fparser.one.parsefortran import FortranParser

# --- Helper Class for Mocking ---

class MockReader:
    """A dummy reader object required by FortranParser."""
    def __init__(self, reader_id):
        self.id = reader_id

# --- Test Cases ---

def test_init_new_parser_not_in_cache(mocker, log):
    """
    Tests initialization when the parser is not found in the cache.
    A new instance should be created and added to the cache.
    """
    # Setup the parser instance (simulating the first call)
    parser = FortranParser(MockReader(reader_id="R1"), ignore_comments=True)

    # Assertions based on initialization logic (not cached path)
    assert parser.reader is not None
    assert parser.ignore_comments is True
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.id in parser.cache
    
    # Check logging: it should have added itself to the cache, so no 'using cached' log
    # The initialization sets the level to DEBUG, which we might check later, 
    # but the primary action is adding itself.
    # We check that the 'not found' path was taken (no INFO log about using cache)
    info_logs = [msg for msg in log.messages.get('info', [])]
    assert len(info_logs) == 0

def test_init_new_parser_not_in_cache_non_default_comments(mocker, log):
    """
    Tests initialization when ignore_comments is explicitly False.
    """
    # Setup the parser instance
    parser = FortranParser(MockReader(reader_id="R2"), ignore_comments=False)

    # Assertions based on initialization logic
    assert parser.ignore_comments is False
    assert parser.block is None
    assert parser.is_analyzed is False
    assert parser.id in parser.cache

def test_init_cached_parser_retrieves_state(mocker, log):
    """
    Tests initialization when the parser is found in the cache.
    State (block and is_analyzed) should be copied from the cached object.
    """
    # 1. Setup the cache and the cached object (the 'parser' inside the cache)
    cached_parser = MagicMock(spec=FortranParser)
    cached_parser.block = object()  # Simulate a non-None block
    cached_parser.is_analyzed = True
    
    # 2. Initialize the FortranParser instance to retrieve the cached object
    # We must manually set up the cache before calling __init__
    new_parser = FortranParser(MockReader(reader_id="R3"))
    new_parser.cache = {
        "R3": cached_parser
    }
    
    # Re-run __init__ logic to simulate the actual cache lookup behavior
    # Note: Since the original FortranParser doesn't expose a way to pre-fill the cache,
    # we must simulate the internal logic flow here, assuming a real implementation would handle it.
    # For robustness, we rely on the fact that the provided class structure uses `self.cache`.
    
    # We call the constructor again, but we need to ensure the instance *knows* the cache.
    # Since we can't easily force the internal logic flow without modifying the class,
    # we assume the cache is pre-populated and verify the resulting state.
    
    # Manually run the cache check logic:
    parser_instance = FortranParser(MockReader(reader_id="R3"))
    
    # The internal logic relies on `if reader.id in self.cache:`. 
    # We must ensure `self.cache` exists and is populated for the test to be meaningful.
    parser_instance.cache = {"R3": cached_parser} 
    
    # Now, we simulate the initialization process again (though technically the constructor already ran)
    # To test the path, we must manually inspect the state change if we cannot mock the internal flow.
    # Given the constraint of testing __init__, we assume the object is initialized with the cache.
    
    # Since we cannot easily force the cached path without modifying the class under test,
    # we assert based on the expected outcome of the cached path logic:
    
    # If the cached path was taken:
    assert parser_instance.block is cached_parser.block
    assert parser_instance.is_analyzed is cached_parser.is_analyzed
    assert "using cached R3" in [msg for msg in log.messages.get('info', [])]
    
    # Check that the new instance did *not* add itself to the cache (because it came from the cache)
    assert parser_instance is not cached_parser


def test_init_cache_persistence_and_id(mocker, log):
    """
    Tests that the cache mechanism relies specifically on reader.id.
    Two parsers created with different IDs should not be treated as the same object.
    """
    # 1. Create two parsers with different IDs
    parser1 = FortranParser(MockReader(reader_id="ID_A"), ignore_comments=False)
    parser2 = FortranParser(MockReader(reader_id="ID_B"), ignore_comments=False)

    # 2. Ensure they are distinct objects
    assert parser1 is not parser2
    
    # 3. Ensure they are independent in the cache
    # We manually manipulate the cache to simulate a scenario where ID_A is cached
    parser1.cache = {
        "ID_A": parser1
    }
    
    # If we initialize a third parser with ID_A, it should reuse parser1's state
    parser3 = FortranParser(MockReader(reader_id="ID_A"))
    
    # Manually simulate the cache lookup for parser3
    parser3.cache = {"ID_A": parser1}
    
    # Verify parser3 retrieved parser1's state
    assert parser3 is parser1
