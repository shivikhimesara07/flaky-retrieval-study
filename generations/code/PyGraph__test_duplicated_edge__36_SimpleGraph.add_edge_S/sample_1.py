import pytest
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex
from py_graph_t.exceptions.SimpleGraphException import (
    LoopDetectedException,
    VertexNotExistsException,
    EdgeDuplicatedException
)

# Helper fixture to set up a basic graph state for testing
@pytest.fixture
def setup_graph():
    """Initializes a SimpleGraph with two existing vertices."""
    g = SimpleGraph()
    # Simulate adding vertices manually since the test setup might not be available
    g.vertices = {
        "a": SimpleVertex("a"),
        "b": SimpleVertex("b")
    }
    g.edges = []
    
    # Mock the show_edge method if we want a consistent return value check
    def mock_show_edge(va, vb):
        return f"Edge created between {va} and {vb}"
    g.show_edge = mock_show_edge
    
    return g

def test_add_edge_success_no_name(setup_graph):
    """Test adding an edge without specifying a name."""
    g = setup_graph
    
    # Act
    result = g.add_edge("a", "b")
    
    # Assert
    assert len(g.edges) == 1
    added_edge = g.edges[0]
    assert isinstance(added_edge, SimpleEdge)
    assert added_edge.name is None
    assert result == "Edge created between a and b"

def test_add_edge_success_with_name(setup_graph):
    """Test adding an edge with a specific name."""
    g = setup_graph
    edge_name = "test_edge"
    
    # Act
    result = g.add_edge("a", "b", name=edge_name)
    
    # Assert
    assert len(g.edges) == 1
    added_edge = g.edges[0]
    assert added_edge.name == edge_name
    assert result == "Edge created between a and b"

def test_add_edge_error_loop_detected(setup_graph):
    """Test adding an edge where start and end vertices are the same (loop)."""
    g = setup_graph
    
    # Act & Assert
    with pytest.raises(LoopDetectedException):
        g.add_edge("a", "a")
    
    # Ensure no edge was added
    assert len(g.edges) == 0

def test_add_edge_error_vertex_a_not_exists(setup_graph):
    """Test adding an edge where the starting vertex does not exist."""
    g = setup_graph
    
    # Act & Assert
    with pytest.raises(VertexNotExistsException):
        g.add_edge("z", "a")
    
    # Ensure no edge was added
    assert len(g.edges) == 0

def test_add_edge_error_vertex_b_not_exists(setup_graph):
    """Test adding an edge where the ending vertex does not exist."""
    g = setup_graph
    
    # Act & Assert
    with pytest.raises(VertexNotExistsException):
        g.add_edge("a", "z")
    
    # Ensure no edge was added
    assert len(g.edges) == 0

def test_add_edge_error_edge_duplicated(setup_graph):
    """Test adding an edge that already exists."""
    g = setup_graph
    
    # Pre-condition: Add the edge once
    g.add_edge("a", "b", name="original")
    
    # Act & Assert
    with pytest.raises(EdgeDuplicatedException):
        g.add_edge("a", "b", name="duplicate_attempt")
    
    # Ensure the count remains 1
    assert len(g.edges) == 1
