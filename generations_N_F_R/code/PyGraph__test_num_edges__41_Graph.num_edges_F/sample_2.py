import pytest
from py_graph_t.Graph import Graph

class TestGraphNumEdges:
    """
    Tests for the Graph.num_edges() method.
    """

    def setup_method(self):
        """Initialize a blank graph before each test."""
        self.graph = Graph()

    def test_num_edges_zero_initially(self):
        """
        Test that a newly created graph has 0 edges.
        """
        assert self.graph.num_edges() == 0

    def test_num_edges_after_adding_edges(self):
        """
        Test that num_edges correctly reflects the number of edges added to the graph.
        """
        # Simulate adding 5 edges
        self.graph.edges = [1, 2, 3, 4, 5]
        assert self.graph.num_edges() == 5

    def test_num_edges_when_edges_are_empty(self):
        """
        Test that num_edges returns 0 even if the edges list is explicitly empty.
        """
        # Manually set the edges list to be empty
        self.graph.edges = []
        assert self.graph.num_edges() == 0

    def test_num_edges_many_edges(self):
        """
        Test with a larger number of edges.
        """
        # Simulate adding 100 edges
        self.graph.edges = list(range(100))
        assert self.graph.num_edges() == 100
