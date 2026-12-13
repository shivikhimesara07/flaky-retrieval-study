import pytest
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.exceptions.SimpleGraphException import (
    LoopDetectedException,
    VertexNotExistsException,
    EdgeDuplicatedException
)

@pytest.fixture
def basic_graph():
    """Fixture to set up a graph with vertices A and B."""
    g = SimpleGraph()
    # Simulate basic vertex addition necessary for edge testing
    g.vertices = {"a": None, "b": None}
    # Ensure the graph structure has methods like show_edge if needed,
    # but for testing add_edge, the state (vertices, edges) is key.
    return g

def test_add_edge_success_no_name(basic_graph):
    """Test successful addition of an edge without a name."""
    # We must assume that the internal SimpleEdge creation and append works
    # and that show_edge returns a result (as per the method signature).
    
    # Since we cannot easily inspect the internal SimpleEdge object after the call
    # without access to private methods, we primarily test the return value's type 
    # and the successful completion.
    
    result = basic_graph.add_edge("a", "b")
    
    # Check that the method did not raise an exception
    assert result is not None
    
    # Check that the edge is actually present in the internal state
    # (This assumes self.edges is accessible, which it is for unit testing purposes)
    assert len(basic_graph.edges) == 1
    
    # Check the properties of the added edge
    added_edge = basic_graph.edges[0]
    assert added_edge.vertex_a is not None
    assert added_edge.vertex_b is not None
    assert added_edge.name is None

def test_add_edge_success_with_name(basic_graph):
    """Test successful addition of an edge with a specific name."""
    
    result = basic_graph.add_edge("b", "a", name="test_edge")
    
    assert result is not None
    
    assert len(basic_graph.edges) == 1
    added_edge = basic_graph.edges[0]
    assert added_edge.name == "test_edge"

# --- Failure Cases ---

def test_add_edge_loop_detected(basic_graph):
    """Test that adding an edge from a vertex to itself raises LoopDetectedException."""
    with pytest.raises(LoopDetectedException):
        basic_graph.add_edge("a", "a")

def test_add_edge_vertex_a_not_exists(basic_graph):
    """Test that adding an edge where the source vertex does not exist raises VertexNotExistsException."""
    with pytest.raises(VertexNotExistsException):
        basic_graph.add_edge("nonexistent_a", "b")

def test_add_edge_vertex_b_not_exists(basic_graph):
    """Test that adding an edge where the target vertex does not exist raises VertexNotExistsException."""
    with pytest.raises(VertexNotExistsException):
        basic_graph.add_edge("a", "nonexistent_b")

def test_add_edge_duplicated(basic_graph):
    """Test that adding a duplicate edge raises EdgeDuplicatedException."""
    
    # Setup: Add the edge once successfully
    basic_graph.add_edge("a", "b", name="dupe_test")
    
    # Attempt to add the exact same edge again
    with pytest.raises(EdgeDuplicatedException):
        basic_graph.add_edge("a", "b", name="dupe_test")
    
    # Ensure only one edge was successfully added
    assert len(basic_graph.edges) == 1
