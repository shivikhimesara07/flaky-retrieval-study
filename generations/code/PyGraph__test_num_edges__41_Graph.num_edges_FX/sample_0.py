import pytest
from py_graph_t.Graph import Graph

class TestGraphNumEdges:
    """
    Tests for Graph.num_edges()
    """

    def setup_method(self):
        """Fixture to set up a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_empty_graph(self):
        """
        Test that num_edges returns 0 when the graph has no edges.
        """
        assert self.graph.num_edges() == 0

    def test_single_edge(self):
        """
        Test that num_edges returns 1 after adding a single edge.
        We assume a method exists to add edges, even if not explicitly provided,
        to simulate normal usage.
        """
        # Mocking an add_edge function for simulation, as the class structure
        # implies this method would exist and manipulate self.edges.
        def add_edge_mock(g, u, v, edge_data):
            g.edges.append({"u": u, "v": v, "data": edge_data})

        add_edge_mock(self.graph, "a", "b", "e1")
        assert self.graph.num_edges() == 1

    def test_multiple_edges(self):
        """
        Test that num_edges returns the correct count for multiple edges.
        """
        def add_edge_mock(g, u, v, edge_data):
            g.edges.append({"u": u, "v": v, "data": edge_data})

        # Add 5 edges
        for i in range(5):
            add_edge_mock(self.graph, "v0", f"v{i}", f"e{i}")

        assert self.graph.num_edges() == 5

    def test_zero_edges_after_operations(self):
        """
        Test that the count remains correct even if vertices are added
        but no edges are added.
        """
        self.graph.vertices["a"] = True
        self.graph.vertices["b"] = True
        assert self.graph.num_edges() == 0
