import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Tests for Graph.num_vertex()
    """

    def setup_method(self):
        """
        Setup a fresh Graph instance before each test.
        """
        self.graph = Graph()

    def test_num_vertex_empty_graph(self):
        """
        Tests that num_vertex returns 0 for a newly initialized graph.
        """
        assert self.graph.num_vertex() == 0

    def test_num_vertex_with_single_vertex(self):
        """
        Tests num_vertex after adding a single vertex.
        """
        # Simulate adding a vertex by adding a key to self.vertices
        self.graph.vertices["A"] = True
        assert self.graph.num_vertex() == 1

    def test_num_vertex_with_multiple_vertices(self):
        """
        Tests num_vertex after adding several vertices.
        """
        self.graph.vertices["A"] = True
        self.graph.vertices["B"] = True
        self.graph.vertices["C"] = True
        self.graph.vertices["D"] = True
        assert self.graph.num_vertex() == 4

    def test_num_vertex_mixed_types(self):
        """
        Tests that the count is accurate regardless of the vertex key type (if supported by dict).
        """
        self.graph.vertices[1] = True
        self.graph.vertices["two"] = True
        self.graph.vertices[(3, 4)] = True
        assert self.graph.num_vertex() == 3
