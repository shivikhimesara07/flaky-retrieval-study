import pytest
from py_graph_t.Graph import Graph

class TestGraphNumEdges:
    """
    Tests for the Graph.num_edges method.
    """
    graph = None

    def setup_method(self):
        """Initializes a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_num_edges_empty_graph(self):
        """
        Tests that num_edges returns 0 when no edges have been added.
        """
        assert self.graph.num_edges() == 0

    def test_num_edges_single_edge(self):
        """
        Tests that num_edges returns 1 when a single edge is added.
        (We simulate adding an edge by appending to self.edges)
        """
        self.graph.edges.append([])
        assert self.graph.num_edges() == 1

    def test_num_edges_multiple_edges(self):
        """
        Tests that num_edges returns the correct count for multiple edges.
        """
        num_edges_to_add = 5
        for _ in range(num_edges_to_add):
            self.graph.edges.append([])
        
        assert self.graph.num_edges() == num_edges_to_add

    def test_num_edges_large_number(self):
        """
        Tests num_edges with a larger quantity of edges.
        """
        num_edges_to_add = 100
        for _ in range(num_edges_to_add):
            self.graph.edges.append([])
        
        assert self.graph.num_edges() == num_edges_to_add
