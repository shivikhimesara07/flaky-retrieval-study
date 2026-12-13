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
    """Sets up a SimpleGraph with two existing vertices."""
    g = SimpleGraph()
    g.vertices = {"a": None, "b": None}
    g.edges = []
    return g

class TestSimpleGraphAddEdge:

    def test_add_edge_successfully_named(self, basic_graph):
        """Test adding a new edge with a name."""
        
        # Pre-check state
        initial_edge_count = len(basic_graph.edges)
        
        # Act
        result = basic_graph.add_edge("a", "b", name="s")
        
        # Assert
        assert len(basic_graph.edges) == initial_edge_count + 1
        assert isinstance(result, SimpleEdge)
        assert result.name == "s"
        assert result.vertex_a is not None
        assert result.vertex_b is not None

    def test_add_edge_successfully_unnamed(self, basic_graph):
        """Test adding a new edge without a name."""
        
        # Pre-check state
        initial_edge_count = len(basic_graph.edges)
        
        # Act
        result = basic_graph.add_edge("b", "a")
        
        # Assert
        assert len(basic_graph.edges) == initial_edge_count + 1
        assert result.name is None

    def test_add_edge_raises_loop_detected_exception(self, basic_graph):
        """Test adding an edge from a vertex to itself."""
        
        # Act & Assert
        with pytest.raises(LoopDetectedException):
            basic_graph.add_edge("a", "a")

    def test_add_edge_raises_vertex_not_exists_source(self, basic_graph):
        """Test adding an edge where the source vertex does not exist."""
        
        # Act & Assert
        with pytest.raises(VertexNotExistsException):
            basic_graph.add_edge("z", "a")

    def test_add_edge_raises_vertex_not_exists_target(self, basic_graph):
        """Test adding an edge where the target vertex does not exist."""
        
        # Act & Assert
        with pytest.raises(VertexNotExistsException):
            basic_graph.add_edge("a", "z")

    def test_add_edge_raises_edge_duplicated_exception(self, basic_graph):
        """Test adding the exact same edge (A->B, name=X) twice."""
        
        # Setup: Add the edge once successfully
        basic_graph.add_edge("a", "b", name="s")
        initial_edge_count = len(basic_graph.edges)

        # Act & Assert: Try to add it again
        with pytest.raises(EdgeDuplicatedException):
            basic_graph.add_edge("a", "b", name="s")
        
        # Ensure only one edge was added
        assert len(basic_graph.edges) == initial_edge_count
