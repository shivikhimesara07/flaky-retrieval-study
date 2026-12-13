import pytest
from py_graph_t.Graph import Graph

class TestGraphNumEdges:
    """
    Tests for the Graph.num_edges method.
    """

    def setup_method(self):
        """
        Initialize a fresh Graph instance before each test.
        """
        self.graph = Graph()

    def test_num_edges_empty_graph(self):
        """
        Test that num_edges returns 0 when the graph is initialized with no edges.
        """
        assert self.graph.num_edges() == 0

    def test_num_edges_with_some_edges(self):
        """
        Test that num_edges correctly counts edges when the internal edges list is populated.
        """
        # Simulate adding 5 edges
        self.graph.edges = [1, 2, 3, 4, 5]
        assert self.graph.num_edges() == 5

    def test_num_edges_with_zero_edges_but_vertices(self):
        """
        Test scenario where vertices might exist, but the edges list is empty.
        (Ensure the count relies solely on the edges list).
        """
        # Manually set vertices to simulate a graph with vertices but no edges
        self.graph.vertices = {1: 'A', 2: 'B'}
        self.graph.edges = []
        assert self.graph.num_edges() == 0

    def test_num_edges_edge_case_single_edge(self):
        """
        Test the edge case of exactly one edge.
        """
        self.graph.edges = [1]
        assert self.graph.num_edges() == 1
