import pytest
from py_graph_t.Graph import Graph

class TestGraphNumEdges:
    """Tests for the num_edges method of the Graph class."""

    def setup_method(self):
        """Initializes a fresh Graph object before each test."""
        self.graph = Graph()

    def test_initial_graph_has_zero_edges(self):
        """
        Test that a newly created graph has 0 edges.
        """
        assert self.graph.num_edges() == 0

    def test_graph_with_one_edge(self):
        """
        Test that the graph correctly reports 1 edge after one edge is added.
        """
        # Simulate adding one edge by manipulating the internal state
        self.graph.edges.append("edge_1")
        assert self.graph.num_edges() == 1

    def test_graph_with_multiple_edges(self):
        """
        Test that the graph correctly reports the total count of multiple added edges.
        """
        # Simulate adding 5 edges
        for i in range(5):
            self.graph.edges.append(f"edge_{i}")
        
        assert self.graph.num_edges() == 5

    def test_graph_with_zero_edges_after_operations(self):
        """
        Test behavior when edges are added and then removed (simulating list modification).
        """
        # Add edges
        self.graph.edges.append("e1")
        self.graph.edges.append("e2")
        
        # Remove one edge
        self.graph.edges.pop()
        
        assert self.graph.num_edges() == 1
