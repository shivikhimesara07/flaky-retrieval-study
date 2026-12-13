import pytest
from ..py_graph_t.Graph import Graph
from ..py_graph_t.edges.SimpleEdge import SimpleEdge
from ..py_graph_t.vertex.SimpleVertex import SimpleVertex
from ..py_graph_t.exceptions.SimpleGraphException import VertexNotExistsException

# Helper function to simulate the necessary internal state for testing
def setup_graph_with_state(vertices_data, edges_data):
    g = Graph()
    g.vertices = {v_id: SimpleVertex(v_id) for v_id in vertices_data}
    g.edges = []
    for edge_info in edges_data:
        # Assuming SimpleEdge takes (source_id, target_id, name)
        # We need a way to simulate edge creation that works with the deletion logic.
        # Since we cannot call the internal add_edge, we manually populate the state:
        e = SimpleEdge(edge_info[0], edge_info[1], edge_info[2])
        g.edges.append(e)
    return g


@pytest.fixture
def clean_graph():
    """A graph with isolated vertices and no edges."""
    v_ids = ["a", "b"]
    return setup_graph_with_state(v_ids, [])

@pytest.fixture
def graph_with_edges():
    """A graph where vertices 'a', 'b', 'c' exist, and edges connect them."""
    # (source, target, name)
    edges = [
        ("a", "b", "e1"),
        ("b", "c", "e2"),
        ("a", "a", "e_loop") # Loop edge
    ]
    v_ids = ["a", "b", "c"]
    return setup_graph_with_state(v_ids, edges)

@pytest.fixture
def graph_with_multiple_connections():
    """A graph where one vertex ('a') is incident to multiple edges."""
    # (source, target, name)
    edges = [
        ("a", "b", "e1"),
        ("a", "c", "e2"),
        ("b", "a", "e3")
    ]
    v_ids = ["a", "b", "c"]
    return setup_graph_with_state(v_ids, edges)


class TestGraphDeleteVertex:
    
    def test_delete_vertex_not_found(self):
        """
        Test that deleting a non-existent vertex raises VertexNotExistsException.
        """
        g = Graph()
        with pytest.raises(VertexNotExistsException):
            g.delete_vertex("d")

    def test_delete_vertex_no_edges(self, clean_graph):
        """
        Test deleting a vertex that is isolated (no incident edges).
        """
        vertex_to_delete = "a"
        initial_vertices_count = len(clean_graph.vertices)
        initial_edges_count = len(clean_graph.edges)

        # Act
        removed_vertex = clean_graph.delete_vertex(vertex_to_delete)

        # Assert
        assert len(clean_graph.vertices) == initial_vertices_count - 1
        assert len(clean_graph.edges) == initial_edges_count
        # We assume SimpleVertex provides a string representation
        assert str(removed_vertex) == f'Vértice {vertex_to_delete}'

    def test_delete_vertex_removes_all_incident_edges(self, graph_with_multiple_connections):
        """
        Test that all edges connected to the target vertex are removed.
        We delete 'a', which is involved in e1 (a->b), e2 (a->c), and e3 (b->a).
        """
        g = graph_with_multiple_connections
        
        # Count initial state
        initial_edges_count = len(g.edges) # Should be 3
        initial_vertices_count = len(g.vertices) # Should be 3

        # Act: Delete vertex 'a'
        g.delete_vertex("a")

        # Assert state changes
        # Vertices 'a', 'b', 'c' -> 'a' is gone, 'b' and 'c' remain
        assert len(g.vertices) == initial_vertices_count - 1
        assert "a" not in g.vertices
        assert "b" in g.vertices
        assert "c" in g.vertices
        
        # Edges incident to 'a' (e1, e2, e3) must be removed.
        # The edges remaining should only be those NOT incident to 'a' (there are none in this setup).
        assert len(g.edges) == 0

    def test_delete_vertex_handles_loops(self, graph_with_edges):
        """
        Test deleting a vertex that is involved in a self-loop edge.
        We delete 'a', which has a loop (a->a).
        """
        g = graph_with_edges
        
        # Initial state check (3 vertices, 3 edges)
        assert len(g.vertices) == 3
        assert len(g.edges) == 3
        
        # Act: Delete vertex 'a'
        g.delete_vertex("a")

        # Assert state changes
        # Vertices 'a', 'b', 'c' -> 'a' is gone, 'b' and 'c' remain
        assert len(g.vertices) == 2
        assert "a" not in g.vertices
        assert "b" in g.vertices
        assert "c" in g.vertices
        
        # The loop edge (a->a) and any other edges connected to 'a' must be gone.
        # The only remaining edges should be those between b and c (which are none in this setup).
        assert len(g.edges) == 0
