import logging
from unittest.mock import Mock, MagicMock
import pytest

# Import the class under test
# Assuming the project structure allows this import path
from fparser.one.parsefortran import FortranParser


# Helper class to simulate a complex cached parser object
class DummyCachedParser:
    def __init__(self, block, is_analyzed):
        self.block = block
        self.is_analyzed = is_analyzed

# Helper class to simulate a reader with an ID
class DummyReader:
    def __init__(self, reader_id):
        self.id = reader_id


def test_init_cache_miss_initialization(mocker):
    """
    Tests the default path when the reader ID is not in the cache.
    Checks basic initialization and cache storage.
    """
    reader = DummyReader(reader_id="A123")
    parser = FortranParser(reader)

    # Assertions for cache miss
    assert parser.cache is not None
    assert parser.is_analyzed is False
    assert parser.block is None
    assert parser.reader is reader
    assert parser.cache[reader.id] is parser

    # Check that the logger was set to DEBUG (this is an internal side effect we test)
    # Since we can't easily inspect the internal logging state in a simple unit test,
    # we rely on the fact that the code executes the line.
    # We could mock the logger itself if we needed to assert the level change.
    pass

def test_init_cache_miss_ignore_comments_default(mocker):
    """
    Tests default behavior (ignore_comments=True) on cache miss.
    """
    reader = DummyReader(reader_id="B456")
    parser = FortranParser(reader)
    assert parser.ignore_comments is True


def test_init_cache_miss_ignore_comments_custom(mocker):
    """
    Tests custom behavior (ignore_comments=False) on cache miss.
    """
    reader = DummyReader(reader_id="C789")
    parser = FortranParser(reader, ignore_comments=False)
    assert parser.ignore_comments is False


def test_init_cache_hit_successful_reuse(mocker):
    """
    Tests the path where the parser is successfully retrieved from the cache.
    Checks if block and is_analyzed are copied correctly.
    """
    # 1. Setup the cache state manually
    # Create a mock cache object that holds a pre-analyzed parser
    mock_cached_parser = DummyCachedParser(
        block="PreAnalyzedBlock",
        is_analyzed=True
    )

    # 2. Create the parser instance
    parser = FortranParser(reader=DummyReader(reader_id="D101"))
    # Manually inject the required cache state
    parser.cache = {
        "D101": mock_cached_parser
    }

    # 3. Re-initialize the parser (this simulates the second call)
    parser_hit = FortranParser(parser.reader, ignore_comments=False)

    # 4. Assertions for cache hit
    assert parser_hit.is_analyzed is True
    assert parser_hit.block == "PreAnalyzedBlock"
    assert parser_hit is parser # It should be the same instance (self is modified in place)
    assert parser_hit.cache["D101"] is mock_cached_parser


def test_init_cache_hit_behavior_consistency(mocker, capsys):
    """
    Tests that the cache hit path correctly copies state and logs an INFO message.
    """
    # 1. Setup the cache state manually
    mock_cached_parser = DummyCachedParser(
        block="SomeBlock",
        is_analyzed=True
    )

    # 2. Setup the first instance (which populates the cache)
    parser1 = FortranParser(DummyReader(reader_id="E202"))
    parser1.cache = {
        "E202": mock_cached_parser
    }

    # 3. Second call (cache hit)
    parser2 = FortranParser(parser1.reader)

    # Assert state transfer
    assert parser2.is_analyzed is True
    assert parser2.block == "SomeBlock"

    # Assert logging behavior (checking the internal log message)
    # Note: This assumes the internal logger is accessible and behaves as expected
    # We check the output captured via capsys
    captured = capsys.readouterr()
    assert "using cached E202" in captured.out or "using cached E202" in captured.err

def test_init_edge_case_empty_reader_id():
    """
    Tests initialization when the reader ID is an empty string.
    """
    reader = DummyReader(reader_id="")
    parser = FortranParser(reader)
    
    assert parser.cache is not None
    assert parser.cache[""] is parser
    assert parser.block is None
