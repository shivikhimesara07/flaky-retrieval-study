import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Tests for the Graph.num_vertex method.
    """
    graph = Graph()

    def setup_method(self):
        # Reset the graph for each test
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
        self.graph.vertices = {} # Ensure clean state
        self.graph.add_vertex("A")
        assert self.graph.num_vertex() == 1

    def test_num_vertex_multiple_vertices(self):
        """
        Test that num_vertex returns the correct count after adding several vertices.
        """
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")
        assert self.graph.num_vertex() == 4

    def test_num_vertex_with_edges(self):
        """
        Test that adding edges does not change the vertex count.
        """
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        
        # Adding edges should not increase the vertex count
        self.graph.add_edge("A", "B", "AB")
        assert self.graph.num_vertex() == 2
