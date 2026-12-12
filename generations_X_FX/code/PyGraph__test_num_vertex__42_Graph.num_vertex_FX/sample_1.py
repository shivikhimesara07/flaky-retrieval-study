import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Tests for the Graph.num_vertex method.
    """

    def setup_method(self):
        """Initialize a fresh Graph instance before every test."""
        self.graph = Graph()

    def test_num_vertex_empty_graph(self):
        """
        GIVEN an empty graph
        WHEN num_vertex is called
        THEN it should return 0
        """
        assert self.graph.num_vertex() == 0

    def test_num_vertex_single_vertex(self):
        """
        GIVEN a graph with one vertex
        WHEN num_vertex is called
        THEN it should return 1
        """
        self.graph.add_vertex("A")
        assert self.graph.num_vertex() == 1

    def test_num_vertex_multiple_vertices(self):
        """
        GIVEN a graph with multiple vertices
        WHEN num_vertex is called
        THEN it should return the correct count
        """
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")
        assert self.graph.num_vertex() == 4

    def test_num_vertex_large_count(self):
        """
        GIVEN a graph where many vertices are added
        WHEN num_vertex is called
        THEN it should return the total count
        """
        num_vertices = 50
        for i in range(num_vertices):
            self.graph.add_vertex(str(i))
        assert self.graph.num_vertex() == num_vertices
