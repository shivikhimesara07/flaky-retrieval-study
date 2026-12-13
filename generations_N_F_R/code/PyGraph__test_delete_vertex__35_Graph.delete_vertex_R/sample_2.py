import pytest
from ..py_graph_t.Graph import Graph
from ..py_graph_t.exceptions.SimpleGraphException import VertexNotExistsException

@pytest.fixture
def empty_graph():
    """Fixture for a completely empty graph."""
    g = Graph()
    # Ensure internal state is minimal
    g.vertices = {}
    g.edges = []
    return g

@pytest.fixture
def graph_with_vertices(empty_graph):
    """Fixture for a graph with vertices but no edges."""
    g = empty_graph
    g.add_vertex("a")
    g.add_vertex("b")
    return g

@pytest.fixture
def graph_with_edges(empty_graph):
    """Fixture for a graph with vertices and edges."""
    g = empty_graph
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    # Standard edges
    g.add_edge("a", "b", name="e1")
    g.add_edge("b", "c", name="e2")
    # Loop edge
    g.add_edge("a", "a", name="e3")
    return g


class TestGraphDeleteVertex:

    def test_delete_vertex_not_found(self, empty_graph):
        """Test that a VertexNotExistsException is raised if the vertex does not exist."""
        with pytest.raises(VertexNotExistsException):
            empty_graph.delete_vertex("z")

    def test_delete_vertex_no_edges_connected(self, graph_with_vertices):
        """Test removal when the vertex has no associated edges."""
        g = graph_with_vertices
        
        # Pre-check state
        initial_vertex_count = len(g.vertices)
        initial_edge_count = len(g.edges)
        
        # Perform deletion
        removed_vertex_data = g.delete_vertex("a")
        
        # Assertions
        assert "a" not in g.vertices
        assert len(g.vertices) == initial_vertex_count - 1
        assert len(g.edges) == initial_edge_count
        assert removed_vertex_data is not None

    def test_delete_vertex_simple_edge_cleanup(self, graph_with_edges):
        """Test removal of a vertex connected by standard edges (e.g., 'b')."""
        g = graph_with_edges
        initial_edges = len(g.edges)
        
        # Vertex 'b' is connected by e1 (a->b) and e2 (b->c)
        # Deleting 'b' should remove e1 and e2.
        removed_vertex_data = g.delete_vertex("b")

        assert "b" not in g.vertices
        assert len(g.vertices) == 2  # a, c remain
        assert len(g.edges) == initial_edges - 2 # e1 and e2 removed
        assert removed_vertex_data is not None

    def test_delete_vertex_loop_edge_cleanup(self, graph_with_edges):
        """Test removal of a vertex that is part of a loop edge (e.g., 'a' in e3)."""
        g = graph_with_edges
        initial_edges = len(g.edges)
        
        # Vertex 'a' is connected by e1 (a->b), e3 (a->a).
        # Deleting 'a' should remove e1 and e3.
        removed_vertex_data = g.delete_vertex("a")

        assert "a" not in g.vertices
        assert len(g.vertices) == 2  # b, c remain
        assert len(g.edges) == initial_edges - 2 # e1 and e3 removed
        assert removed_vertex_data is not None

    def test_delete_vertex_multiple_edge_cleanup(self, graph_with_edges):
        """Test removal of a vertex connected to multiple types of edges (e.g., 'a' if it had more edges)."""
        # We rely on the structure of the fixture:
        # 'a' is connected to e1 (a->b) and e3 (a->a).
        
        g = graph_with_edges
        initial_edges = len(g.edges)
        
        # Deleting 'a'
        removed_vertex_data = g.delete_vertex("a")

        assert "a" not in g.vertices
        assert len(g.edges) < initial_edges
        # Check that the removal logic successfully cleans up
        
        # Check that the remaining edges (e.g., e2: b->c) are still intact
        # This test is complex without knowing the internal structure of SimpleEdge, 
        # but we can verify the count reduction is correct.
        
        # If e1 (a->b) and e3 (a->a) are removed, 3 edges -> 1 edge (e2)
        assert len(g.edges) == 1 

    def test_delete_vertex_retains_other_edges(self, graph_with_edges):
        """Ensure that edges not connected to the deleted vertex remain."""
        g = graph_with_edges
        
        # Delete vertex 'a'
        g.delete_vertex("a")
        
        # Edges connected to 'a' (e1, e3) should be gone.
        # Edge e2 (b->c) should remain.
        
        # We verify the count (which should be 1)
        assert len(g.edges) == 1
        
        # We also verify that the remaining vertices (b, c) exist
        assert "b" in g.vertices
        assert "c" in g.vertices
