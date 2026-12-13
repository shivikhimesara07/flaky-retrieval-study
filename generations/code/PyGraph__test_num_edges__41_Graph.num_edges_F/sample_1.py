import pytest
from py_graph_t.Graph import Graph


class TestGraphNumEdges:
    """
    Tests for the Graph.num_edges method.
    """

    def setup_method(self):
        """
        Setup for tests that require a fresh graph instance.
        """
        self.graph = Graph()

    def test_empty_graph_has_zero_edges(self):
        """
        Test that a newly initialized graph reports 0 edges.
        """
        assert self.graph.num_edges() == 0

    def test_graph_with_some_edges(self):
        """
        Test that the number of edges is correctly reported when edges are added.
        """
        # Manually simulate adding edges
        self.graph.edges = [1, 2, 3]
        assert self.graph.num_edges() == 3

    def test_graph_with_many_edges(self):
        """
        Test the function with a larger number of edges.
        """
        # Simulate adding 10 edges
        self.graph.edges = list(range(10))
        assert self.graph.num_edges() == 10

    def test_graph_with_zero_edges_after_modification(self):
        """
        Test the function reports 0 when the edges list is empty.
        """
        self.graph.edges = []
        assert self.graph.num_edges() == 0
