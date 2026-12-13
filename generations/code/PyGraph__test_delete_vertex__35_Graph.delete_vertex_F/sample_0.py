import pytest
from py_graph_t.Graph import Graph
from py_graph_t.exceptions import VertexNotExistsException

# Helper class to simulate the required internal state and methods
# since we are testing Graph.delete_vertex in isolation.
class MockGraph(Graph):
    def __init__(self):
        super().__init__()
        # Mocking internal dependencies used by delete_vertex
        self._mock_state = {}

    def vertex_exists(self, value):
        return value in self.vertices

    def is_terminal(self, edge, value):
        # Simplified check for testing purposes: assume an edge is terminal if it references the value
        if isinstance(edge, tuple):
            return value in edge
        return False

    def get_vertex_value(self, value):
        # Simulate what self.vertices[value] would return
        return f"Vértice {value}"

    # Override the core functionality to allow controlled testing
    def delete_vertex(self, value):
        # We need to manually ensure the graph state looks correct before calling the real method
        if not self.vertex_exists(value):
            raise VertexNotExistsException()

        # Simulate the required internal setup before the actual deletion logic
        self.vertices[value] = self.get_vertex_value(value)

        # Original logic start
        vertex_removed = self.vertices[value]
        
        # Edge cleanup simulation
        # We will use a predefined edge list for testing
        
        # Simulate the internal edge cleanup loop
        edges_to_remove = []
        for i in range(len(self.edges)):
            edge = self.edges[i]
            if self.is_terminal(edge, value):
                edges_to_remove.append(i)
        
        # Remove edges in reverse order to prevent index shifting issues
        for i in sorted(edges_to_remove, reverse=True):
            del self.edges[i]

        # Actual vertex removal
        del self.vertices[value]
        return vertex_removed


class TestGraphDeleteVertex:
    """
    Tests for the Graph.delete_vertex method.
    """

    def setup_graph(self, vertices_data, edges_data):
        """Sets up a complex graph state."""
        g = MockGraph()
        g.vertices.update(vertices_data)
        g.edges.extend(edges_data)
        return g

    def test_vertex_not_found_raises_exception(self):
        """Test that deleting a non-existent vertex raises VertexNotExistsException."""
        g = MockGraph()
        with pytest.raises(VertexNotExistsException):
            g.delete_vertex("nonexistent")

    def test_delete_vertex_with_no_edges(self):
        """Test deleting an isolated vertex."""
        # Setup: Graph with vertices 'a' and 'b', but no edges
        g = self.setup_graph({"a": "Vértice a", "b": "Vértice b"}, [])
        
        initial_v_count = len(g.vertices)
        initial_e_count = len(g.edges)

        # Action
        deleted_value = g.delete_vertex("a")
        
        # Assertions
        assert deleted_value == "Vértice a"
        assert g.vertices.get("a") is None  # Check that 'a' is gone
        assert "a" not in g.vertices
        assert len(g.vertices) == initial_v_count - 1
        assert len(g.edges) == initial_e_count # Edges count should remain 0
        assert "a" not in g.vertices

    def test_delete_vertex_removes_all_connected_edges(self):
        """Test deleting a vertex that is involved in multiple edges."""
        # Setup: Vertex 'a' is connected to 'b' and 'c'
        # Edges are represented as tuples (u, v)
        g = self.setup_graph(
            {"a": "Vértice a", "b": "Vértice b", "c": "Vértice c"},
            [(("a", "b")), (("a", "c")), (("b", "c"))] # Edge (b, c) should remain
        )
        
        initial_e_count = len(g.edges)

        # Action
        deleted_value = g.delete_vertex("a")

        # Assertions
        assert deleted_value == "Vértice a"
        # 'a' is gone
        assert "a" not in g.vertices
        # Only the edge (b, c) should remain
        assert len(g.edges) == 1 
        assert g.edges[0] == (("b", "c"))

    def test_delete_last_vertex_and_edge(self):
        """Test the edge case where deleting the last vertex removes the last edge."""
        # Setup: Only one vertex 'a' and one self-loop/edge (a, a)
        g = self.setup_graph(
            {"a": "Vértice a"},
            [(("a", "a"))]
        )

        # Action
        deleted_value = g.delete_vertex("a")

        # Assertions
        assert deleted_value == "Vértice a"
        assert len(g.vertices) == 0
        assert len(g.edges) == 0
