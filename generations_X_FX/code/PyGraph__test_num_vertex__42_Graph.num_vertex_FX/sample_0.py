import pytest
from py_graph_t.Graph import Graph

class TestGraphNumVertex:
    """
    Tests for Graph.num_vertex method.
    """

    def setup_method(self):
        """Setup a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_num_vertex_empty_graph(self):
        """Test that num_vertex returns 0 for a freshly initialized graph."""
        assert self.graph.num_vertex() == 0

    def test_num_vertex_single_vertex(self):
        """Test that num_vertex returns 1 after adding a single vertex."""
        self.graph.vertices = {}  # Ensure clean state just in case
        self.graph.vertices["a"] = {} # Simulate adding a vertex
        assert self.graph.num_vertex() == 1

    def test_num_vertex_multiple_vertices(self):
        """Test that num_vertex returns the correct count after adding multiple vertices."""
        # Simulate adding 5 distinct vertices
        self.graph.vertices = {"a": {}, "b": {}, "c": {}, "d": {}, "e": {}}
        assert self.graph.num_vertex() == 5

    def test_num_vertex_after_sequential_additions(self):
        """Test num_vertex after sequentially adding several vertices."""
        # We rely on the fact that the underlying implementation uses self.vertices
        # and assume a hypothetical 'add_vertex' method would populate it.
        # Since we only have the internal structure, we simulate the additions.
        
        # Add 1
        self.graph.vertices["v1"] = {}
        assert self.graph.num_vertex() == 1

        # Add 2
        self.graph.vertices["v2"] = {}
        assert self.graph.num_vertex() == 2

        # Add 3
        self.graph.vertices["v3"] = {}
        assert self.graph.num_vertex() == 3
        
        # Add 10
        for i in range(4, 11):
            self.graph.vertices[str(i)] = {}
        
        # Total should be 3 + 8 = 11
        assert self.graph.num_vertex() == 11
