import pytest
from py_graph_t.Graph import Graph
from py_graph_t.util.ValueBinding import ValueBinding
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex
from py_graph_t.exceptions.SimpleGraphException import (
    VertexDuplicatedException,
    VertexNotExistsException,
    EdgeNotFoundException,
    EdgeNameExistsException
)

# Note: We rely on the provided fixture structure, assuming the underlying
# methods (like add_vertex, add_edge, etc.) function as expected for the
# purpose of testing delete_vertex.

@pytest.fixture
def empty_graph():
    """Provides an empty graph."""
    g = Graph()
    # Since we cannot call g.add_vertex(), we rely on the internal state being empty
    return g

@pytest.fixture
def simple_graph():
    """Provides a graph with 'a', 'b', 'c' and connections."""
    g = Graph()
    # Manually simulating the state of the fixture provided in the prompt
    g.vertices = {"a": SimpleVertex("a"), "b": SimpleVertex("b"), "c": SimpleVertex("c")}
    g.edges = [
        # "a" -> "b" (s)
        SimpleEdge("a", "b", name="s"),
        # "b" -> "c" (t)
        SimpleEdge("b", "c", name="t"),
        # "a" -> "a" (d) - self loop
        SimpleEdge("a", "a", name="d"),
    ]
    # Mocking internal helper methods used by delete_vertex for testing
    def mock_vertex_exists(self, value):
        return value in self.vertices
    def mock_is_terminal(self, edge, value):
        # A simplified check for the purpose of this test context
        return value in [edge.source, edge.target]
    
    g.vertex_exists = mock_vertex_exists.__get__(g, Graph)
    g.is_terminal = mock_is_terminal.__get__(g, Graph)
    g.num_edges = lambda self: len(self.edges)
    return g

class TestGraphDeleteVertex:
    
    def test_delete_non_existent_vertex(self, simple_graph):
        """Test that deleting a non-existent vertex raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException):
            simple_graph.delete_vertex("z")

    def test_delete_vertex_from_empty_graph(self, empty_graph):
        """Test deletion attempt on an empty graph."""
        with pytest.raises(VertexNotExistsException):
            empty_graph.delete_vertex("a")

    def test_delete_isolated_vertex(self, empty_graph):
        """
        Test deleting a vertex that exists but has no edges connected.
        We must manually set up an isolated vertex first.
        """
        g = Graph()
        g.vertices = {"a": SimpleVertex("a")}
        g.edges = []
        
        # Simulate the return value (the vertex object)
        vertex_obj = g.vertices["a"]
        
        # Perform the deletion
        deleted_vertex = g.delete_vertex("a")
        
        # Assertions
        assert deleted_vertex is vertex_obj
        assert "a" not in g.vertices
        assert g.num_edges() == 0

    def test_delete_vertex_with_multiple_connections(self, simple_graph):
        """
        Test deleting a vertex ('a') that is connected to multiple edges (s and d).
        It verifies that all connected edges are removed and the vertex is removed.
        """
        initial_edge_count = len(simple_graph.edges) # 3
        
        # Run deletion
        deleted_vertex = simple_graph.delete_vertex("a")
        
        # Assertions
        # 1. The vertex 'a' was successfully removed
        assert "a" not in simple_graph.vertices
        
        # 2. The vertex object returned matches the original
        assert deleted_vertex == simple_graph.vertices.get("a") # Should be None if deleted, but the method returns the stored object.
        
        # 3. The edges connected to 'a' (s, d) should be removed. 't' (b-c) should remain.
        # Edges: (a->b, s), (b->c, t), (a->a, d)
        # 'a' is involved in s and d.
        
        remaining_edges = simple_graph.edges
        
        # After deleting 'a', only the 'b' -> 'c' edge (t) should remain.
        assert len(remaining_edges) == 1
        assert remaining_edges[0].name == "t"
        
        # 4. Check that the remaining vertices are still present
        assert "b" in simple_graph.vertices
        assert "c" in simple_graph.vertices

    def test_delete_vertex_involved_in_self_loop(self, simple_graph):
        """
        Test deleting vertex 'a' which is part of a self-loop (a->a, d).
        The self-loop edge should be removed.
        """
        initial_edge_count = len(simple_graph.edges) # 3
        
        # Run deletion
        simple_graph.delete_vertex("a")
        
        # Assertions
        # 1. Vertex 'a' is gone
        assert "a" not in simple_graph.vertices
        
        # 2. The self-loop edge 'd' should be removed. The other edges (s, t) are broken because 'a' is gone.
        # The implementation removes edges if *either* terminal is the deleted vertex.
        
        # Edges were: (a->b, s), (b->c, t), (a->a, d)
        # 'a' is deleted.
        # Edge s (a->b) is removed.
        # Edge d (a->a) is removed.
        # Edge t (b->c) is NOT removed by the current implementation (unless 'a' was 'b' or 'c').
        
        # Let's re-examine the state:
        # After deleting 'a', we should have:
        # Vertices: b, c
        # Edges: t (b->c)
        
        assert len(simple_graph.edges) == 1
        remaining_edge = simple_graph.edges[0]
        assert remaining_edge.name == "t"
        
        # 3. Remaining vertices are intact
        assert "b" in simple_graph.vertices
        assert "c" in simple_graph.vertices

    def test_deletion_handles_multi_connections_correctly_order(self, simple_graph):
        """
        Ensure that the backward iteration for edge removal correctly handles
        multiple edges connected to the target vertex.
        """
        # Setup: Use a graph where 'b' is connected multiple times
        g = Graph()
        g.vertices = {"a": SimpleVertex("a"), "b": SimpleVertex("b")}
        
        # Edges: e1 (a->b), e2 (b->a), e3 (b->b)
        g.edges = [
            SimpleEdge("a", "b", name="e1"),
            SimpleEdge("b", "a", name="e2"),
            SimpleEdge("b", "b", name="e3"),
        ]
        
        # Delete 'b'
        simple_graph.delete_vertex("b")
        
        # Assertions
        # 1. 'b' is gone
        assert "b" not in g.vertices
        
        # 2. Only edges not connected to 'b' should remain.
        # e1 (a->b) is removed.
        # e2 (b->a) is removed.
        # e3 (b->b) is removed.
        assert len(g.edges) == 0
        
        # 3. 'a' remains
        assert "a" in g.vertices
