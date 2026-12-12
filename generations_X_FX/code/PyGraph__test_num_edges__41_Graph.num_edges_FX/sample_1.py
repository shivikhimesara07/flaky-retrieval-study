import pytest
from py_graph_t.Graph import Graph

class TestGraphNumEdges:
    """
    Tests for the Graph.num_edges method.
    """

    def setup_method(self):
        """
        Set up a fresh Graph instance before each test.
        """
        self.graph = Graph()

    def test_num_edges_initial(self):
        """
        Test that a newly created graph has zero edges.
        """
        assert self.graph.num_edges() == 0

    def test_num_edges_one_edge(self):
        """
        Test that the count correctly increases when one edge is added.
        (Simulating edge addition by modifying the internal list)
        """
        self.graph.edges.append("e1")
        assert self.graph.num_edges() == 1

    def test_num_edges_multiple_edges(self):
        """
        Test that the count accurately reflects multiple added edges.
        """
        self.graph.edges.append("e1")
        self.graph.edges.append("e2")
        self.graph.edges.append("e3")
        assert self.graph.num_edges() == 3

    def test_num_edges_empty_after_removal(self):
        """
        Test the count when edges are added and then removed (simulated).
        """
        self.graph.edges.append("e1")
        self.graph.edges.append("e2")
        self.graph.edges.pop(0) # Remove one edge
        assert self.graph.num_edges() == 1
        self.graph.edges.pop() # Remove the last edge
        assert self.graph.num_edges() == 0
