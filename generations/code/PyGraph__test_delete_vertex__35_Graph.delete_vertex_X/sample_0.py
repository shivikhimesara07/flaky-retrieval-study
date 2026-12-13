import pytest
from py_graph_t.Graph import Graph
from py_graph_t.exceptions import VertexNotExistsException


class TestGraphDeleteVertex:
    """
    Tests for the Graph.delete_vertex method.
    """

    def setup_method(self):
        """Initialize a fresh graph before each test."""
        self.graph = Graph()

    def test_delete_vertex_non_existent(self):
        """Test that deleting a non-existent vertex raises VertexNotExistsException."""
        with pytest.raises(VertexNotExistsException):
            self.graph.delete_vertex("nonexistent_vertex")

    def test_delete_isolated_vertex(self):
        """Test deleting a vertex that has no associated edges."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")

        # Ensure initial state
        initial_vertex_count = self.graph.num_vertex()
        initial_edge_count = len(self.graph.edges)

        # Delete A
        removed_data = self.graph.delete_vertex("A")

        # Assertions
        assert removed_data is not None
        assert self.graph.num_vertex() == initial_vertex_count - 1
        assert len(self.graph.edges) == initial_edge_count
        assert "A" not in self.graph.vertices

    def test_delete_vertex_with_edges(self):
        """Test deleting a vertex that is connected to other vertices, ensuring edges are removed."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")

        # Add edges involving A
        self.graph.add_edge("A", "B", "ab")
        self.graph.add_edge("A", "C", "ac")

        initial_vertex_count = self.graph.num_vertex()
        initial_edge_count = len(self.graph.edges)

        # Delete A
        removed_data = self.graph.delete_vertex("A")

        # Assertions
        assert removed_data is not None
        assert self.graph.num_vertex() == initial_vertex_count - 1
        # Only the edges involving A should be gone (2 edges removed)
        assert len(self.graph.edges) == initial_edge_count - 2
        assert "A" not in self.graph.vertices
        # Ensure B and C still exist
        assert "B" in self.graph.vertices
        assert "C" in self.graph.vertices

    def test_delete_vertex_all_edges_removed_correctly_order(self):
        """
        Test deletion when multiple edges are present, ensuring backward iteration and removal works.
        """
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")

        # Add edges: (A, B), (A, C), (B, C)
        self.graph.add_edge("A", "B", "ab")
        self.graph.add_edge("A", "C", "ac")
        self.graph.add_edge("B", "C", "bc") # This edge should remain after deleting A

        initial_edge_count = len(self.graph.edges) # Should be 3

        # Delete A
        self.graph.delete_vertex("A")

        # Assertions
        # Edges (A, B) and (A, C) should be gone. (B, C) should remain.
        assert len(self.graph.edges) == initial_edge_count - 2
        assert "A" not in self.graph.vertices
        assert "B" in self.graph.vertices
        assert "C" in self.graph.vertices

    def test_delete_last_vertex(self):
        """Test deleting the only remaining vertex in the graph."""
        self.graph.add_vertex("OnlyOne")

        assert self.graph.num_vertex() == 1
        self.graph.delete_vertex("OnlyOne")

        assert self.graph.num_vertex() == 0
        assert len(self.graph.edges) == 0
        assert len(self.graph.vertices) == 0
