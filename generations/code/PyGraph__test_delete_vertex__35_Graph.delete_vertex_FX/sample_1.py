import pytest
from py_graph_t.Graph import Graph
# Assuming VertexNotExistsException is available in the same context as Graph
# If not, we must assume it's importable from py_graph_t.exceptions
from py_graph_t.exceptions import VertexNotExistsException

class TestGraphDeleteVertex:
    """
    Unit tests for Graph.delete_vertex method.
    """

    def setup_method(self):
        """Initialize a fresh graph before each test."""
        self.graph = Graph()

    def test_delete_vertex_no_edges(self):
        """Test deleting a vertex that has no connected edges."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")

        # Delete A
        removed_info = self.graph.delete_vertex("A")

        # Assertions
        assert self.graph.num_vertex() == 1
        assert "A" not in self.graph.vertices
        assert str(removed_info) == "Vértice A"
        assert len(self.graph.edges) == 0

    def test_delete_vertex_with_edges(self):
        """Test deleting a vertex connected by multiple edges."""
        # Setup a complex graph structure
        self.graph.add_vertex("A") # Vertex to be deleted
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")

        # Edges connected to A
        self.graph.add_edge("A", "B", "AB") # Outgoing
        self.graph.add_edge("C", "A", "CA") # Incoming
        self.graph.add_edge("A", "D", "AD") # Outgoing

        # Edge not connected to A (should remain)
        self.graph.add_edge("B", "C", "BC")

        # Initial state check
        assert self.graph.num_vertex() == 4
        assert len(self.graph.edges) == 4

        # Delete A
        removed_info = self.graph.delete_vertex("A")

        # Assertions
        # 1. Vertex count check (4 - 1 = 3)
        assert self.graph.num_vertex() == 3
        # 2. Vertex existence check
        assert "A" not in self.graph.vertices
        # 3. Return value check
        assert str(removed_info) == "Vértice A"
        # 4. Edge count check (4 initial edges - 3 connected to A = 1 remaining)
        assert len(self.graph.edges) == 1
        # 5. Verify the remaining edge exists
        remaining_edge = self.graph.edges[0]
        assert remaining_edge[0] == "B"
        assert remaining_edge[1] == "C"

    def test_delete_vertex_in_large_graph(self):
        """Test deletion in a scenario with many vertices and edges."""
        # Setup
        self.graph.add_vertex("V1")
        self.graph.add_vertex("V2")
        self.graph.add_vertex("V3")
        self.graph.add_vertex("V4")

        # Edges connected to V2 (the target)
        self.graph.add_edge("V1", "V2", "E12")
        self.graph.add_edge("V3", "V2", "E32")
        self.graph.add_edge("V2", "V4", "E24")
        # Edge not connected to V2
        self.graph.add_edge("V1", "V3", "E13")

        initial_vertex_count = 4
        initial_edge_count = 4

        # Delete V2
        removed_info = self.graph.delete_vertex("V2")

        # Assertions
        assert self.graph.num_vertex() == initial_vertex_count - 1
        assert len(self.graph.edges) == initial_edge_count - 3
        assert str(removed_info) == "Vértice V2"
        assert "V2" not in self.graph.vertices

    def test_delete_vertex_not_exist(self):
        """Test that attempting to delete a non-existent vertex raises VertexNotExistsException."""
        self.graph.add_vertex("A")

        with pytest.raises(VertexNotExistsException):
            self.graph.delete_vertex("Z")
