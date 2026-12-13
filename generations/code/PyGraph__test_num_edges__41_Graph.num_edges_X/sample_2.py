import pytest
from py_graph_t.Graph import Graph

class TestGraphNumEdges:
    """
    Tests for the Graph.num_edges method.
    """
    def setup_method(self):
        """Initialize a fresh Graph object before every test."""
        self.graph = Graph()

    def test_num_edges_empty_graph(self):
        """
        Test that num_edges returns 0 when the graph has no edges.
        """
        assert self.graph.num_edges() == 0

    def test_num_edges_with_single_edge(self):
        """
        Test that num_edges returns 1 when exactly one edge is present.
        """
        # Directly manipulating the internal state for testing purposes
        self.graph.edges.append("edge1")
        assert self.graph.num_edges() == 1

    def test_num_edges_with_multiple_edges(self):
        """
        Test that num_edges returns the correct count for multiple edges.
        """
        # Add 3 edges
        self.graph.edges.append("e1")
        self.graph.edges.append("e2")
        self.graph.edges.append("e3")
        assert self.graph.num_edges() == 3

    def test_num_edges_after_addition(self):
        """
        Test that num_edges reflects the count correctly after adding more edges.
        """
        self.graph.edges.append("e1")
        assert self.graph.num_edges() == 1

        self.graph.edges.append("e2")
        assert self.graph.num_edges() == 2

        self.graph.edges.append("e3")
        assert self.graph.num_edges() == 3

    def test_num_edges_after_modification(self):
        """
        Test that num_edges reflects the count correctly after removing edges.
        (Simulates edge removal by pop())
        """
        # Start with 3 edges
        self.graph.edges.append("e1")
        self.graph.edges.append("e2")
        self.graph.edges.append("e3")
        assert self.graph.num_edges() == 3

        # Remove the first edge
        self.graph.edges.pop(0)
        assert self.graph.num_edges() == 2
