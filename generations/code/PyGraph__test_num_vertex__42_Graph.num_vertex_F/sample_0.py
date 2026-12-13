import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Unit tests for Graph.num_vertex().
    """

    def setup_method(self):
        # Initialize a fresh graph instance before each test
        self.graph = Graph()

    def test_num_vertex_empty_graph(self):
        """
        Test that num_vertex returns 0 for a newly initialized graph.
        """
        assert self.graph.num_vertex() == 0

    def test_num_vertex_single_vertex(self):
        """
        Test that num_vertex returns 1 after adding one vertex.
        (Assuming a method like add_vertex exists and modifies self.vertices)
        """
        # Manually simulate vertex addition by modifying the internal state for testing purposes
        self.graph.vertices = {"v1": {}}
        assert self.graph.num_vertex() == 1

    def test_num_vertex_multiple_vertices(self):
        """
        Test that num_vertex returns N after adding N vertices.
        """
        # Manually simulate adding 5 distinct vertices
        self.graph.vertices = {
            "a": {},
            "b": {},
            "c": {},
            "d": {},
            "e": {}
        }
        assert self.graph.num_vertex() == 5

    def test_num_vertex_zero_vertices_after_removal_simulation(self):
        """
        Test that num_vertex returns 0 if the vertex dictionary is empty.
        """
        # Simulate a state where all vertices have been removed
        self.graph.vertices = {}
        assert self.graph.num_vertex() == 0
