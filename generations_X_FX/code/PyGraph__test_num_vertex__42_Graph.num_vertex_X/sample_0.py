import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Tests for Graph.num_vertex()
    """

    def setup_method(self):
        # Initialize a fresh Graph instance before each test
        self.graph = Graph()

    def test_empty_graph(self):
        """
        Tests that num_vertex returns 0 when the graph has no vertices.
        """
        assert self.graph.num_vertex() == 0

    def test_single_vertex(self):
        """
        Tests that num_vertex returns 1 when a single vertex is added.
        (Assuming Graph has an add_vertex method, even if not provided in context, 
        it's necessary to populate self.vertices).
        """
        # Note: Assuming an add_vertex method exists for functional testing
        # If it strictly relies on the provided context, we might simulate adding
        # by manipulating internal state, but standard practice suggests using API.
        self.graph.vertices["A"] = {} # Simulating adding a vertex
        assert self.graph.num_vertex() == 1

    def test_multiple_vertices(self):
        """
        Tests that num_vertex returns the correct count for multiple vertices.
        """
        # Add several vertices
        self.graph.vertices["A"] = {}
        self.graph.vertices["B"] = {}
        self.graph.vertices["C"] = {}
        self.graph.vertices["D"] = {}
        
        # Total of 4 vertices
        assert self.graph.num_vertex() == 4

    def test_large_number_of_vertices(self):
        """
        Tests num_vertex with a larger, randomized number of vertices.
        """
        num_vertices = 50
        for i in range(num_vertices):
            # Adding vertices by setting keys in self.vertices
            self.graph.vertices[str(i)] = {}
        
        assert self.graph.num_vertex() == num_vertices
