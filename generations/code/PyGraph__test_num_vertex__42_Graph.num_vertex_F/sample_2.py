import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Tests for the Graph.num_vertex() method.
    """

    def setup_method(self):
        """Initializes a fresh Graph object before each test."""
        self.graph = Graph()

    def test_num_vertex_empty_graph(self):
        """
        Test that num_vertex returns 0 when the graph is initialized empty.
        """
        assert self.graph.num_vertex() == 0

    def test_num_vertex_single_vertex(self):
        """
        Test that num_vertex returns 1 after adding one vertex.
        """
        self.graph.vertices = {"A": {}} # Simulate vertex addition
        assert self.graph.num_vertex() == 1

    def test_num_vertex_multiple_vertices(self):
        """
        Test that num_vertex returns the correct count after adding several vertices.
        """
        # Manually manipulate self.vertices to simulate multiple additions
        self.graph.vertices = {
            "A": {},
            "B": {},
            "C": {},
            "D": {}
        }
        assert self.graph.num_vertex() == 4

    def test_num_vertex_after_adding_vertices_sequentially(self):
        """
        Test the count dynamically as vertices are 'added' (by modifying the internal state).
        """
        # Simulating sequential addition
        self.graph.vertices = {}
        self.graph.vertices["v1"] = {}
        assert self.graph.num_vertex() == 1

        self.graph.vertices["v2"] = {}
        assert self.graph.num_vertex() == 2

        self.graph.vertices["v3"] = {}
        assert self.graph.num_vertex() == 3
