import pytest
from py_graph_t.Graph import Graph

class TestGraphNumEdges:
    """
    Tests for Graph.num_edges()
    """

    def setup_method(self):
        # Initialize a fresh Graph instance before every test
        self.graph = Graph()

    def test_empty_graph(self):
        """
        Test that num_edges returns 0 when no edges have been added.
        """
        assert self.graph.num_edges() == 0

    def test_single_edge(self):
        """
        Test that num_edges returns 1 after adding a single edge.
        (We assume there is an add_edge method available for testing context)
        """
        # Since the internal structure relies on self.edges, we simulate adding an edge
        # by directly modifying the internal list or assuming an add_edge method exists.
        # Assuming a standard API where add_edge populates self.edges.
        self.graph.edges.append(("a", "b"))
        assert self.graph.num_edges() == 1

    def test_multiple_edges(self):
        """
        Test that num_edges returns the correct count after adding multiple edges.
        """
        # Simulate adding 5 edges
        for i in range(5):
            self.graph.edges.append((f"v{i}", f"v{i+1}"))

        assert self.graph.num_edges() == 5

    def test_zero_edges_after_reset(self):
        """
        Test that the graph starts at zero edges, even if other actions occur (e.g., adding vertices).
        """
        self.graph.vertices["a"] = 1
        self.graph.vertices["b"] = 2
        # Ensure self.edges remains empty
        assert self.graph.num_edges() == 0
