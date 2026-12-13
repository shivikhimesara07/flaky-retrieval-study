import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Tests for the Graph.num_vertex method.
    """
    def setup_method(self):
        """Initialize a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_num_vertex_empty_graph(self):
        """Test that num_vertex returns 0 when the graph has no vertices."""
        assert self.graph.num_vertex() == 0

    def test_num_vertex_single_vertex(self):
        """Test that num_vertex returns 1 when a single vertex is added."""
        self.graph.vertices = {} # Ensure clean state
        self.graph.vertices["a"] = None # Simulate adding a vertex
        assert self.graph.num_vertex() == 1

    def test_num_vertex_multiple_vertices(self):
        """Test that num_vertex returns the correct count when multiple vertices are added."""
        # Simulate adding 5 vertices
        self.graph.vertices = {"a": None, "b": None, "c": None, "d": None, "e": None}
        assert self.graph.num_vertex() == 5
        
    def test_num_vertex_after_additions(self):
        """Test num_vertex after adding several vertices."""
        self.graph.add_vertex("v1")
        self.graph.add_vertex("v2")
        self.graph.add_vertex("v3")
        self.graph.add_vertex("v4")
        
        # Ensure edges do not affect the vertex count
        self.graph.edges.append(("v1", "v2"))
        
        assert self.graph.num_vertex() == 4
