import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Tests for Graph.num_vertex() method.
    """
    def setup_method(self):
        # Initialize a fresh graph before each test
        self.graph = Graph()

    def test_initial_state_zero_vertices(self):
        """
        Test that num_vertex returns 0 when the graph is newly created.
        """
        assert self.graph.num_vertex() == 0

    def test_one_vertex_added(self):
        """
        Test that num_vertex returns 1 after adding a single vertex.
        """
        # We assume the existence of an add_vertex method based on the provided test context
        self.graph.add_vertex("A")
        assert self.graph.num_vertex() == 1

    def test_multiple_vertices_added(self):
        """
        Test that num_vertex correctly counts multiple vertices.
        """
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        assert self.graph.num_vertex() == 3

    def test_vertex_count_stability_after_edges(self):
        """
        Test that num_vertex is unaffected by adding edges.
        """
        # Setup graph with vertices
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        
        # Add edges (assuming edges are represented by a method like add_edge)
        # The number of vertices should not change.
        self.graph.add_edge("A", "B")
        self.graph.add_edge("B", "A")

        assert self.graph.num_vertex() == 2
