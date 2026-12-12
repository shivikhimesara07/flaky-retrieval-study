import pytest
from py_graph_t.Graph import Graph
# Assuming SimpleVertex is available in the environment where Graph is defined
# Since the provided method uses SimpleVertex, we assume it's available for testing purposes.
# If not available, we must mock it, but for this exercise, we assume the dependencies are correctly set up.
from py_graph_t.SimpleVertex import SimpleVertex

class TestGraphCheckRegularGraph:
    """
    Tests for Graph.check_regular_graph
    """

    def setup_method(self):
        """Setup a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_empty_graph_is_regular(self):
        """Test case: An empty graph is considered regular (vacuously true)."""
        assert self.graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self):
        """Test case: A graph with one vertex and no edges is regular (degree 0)."""
        self.graph.vertices['v1'] = 'v1' # Simulate adding a vertex
        # The method iterates over self.vertices, so we need to populate it correctly.
        # Note: Since the provided Graph class only shows self.vertices = dict(),
        # we simulate vertex existence by adding a key.
        self.graph.vertices = {'v1': 'v1'}
        assert self.graph.check_regular_graph() is True

    def test_regular_graph_k3_triangle(self):
        """Test case: A complete graph K3 (triangle) is 2-regular."""
        self.graph.vertices = {'a': 'a', 'b': 'b', 'c': 'c'}
        self.graph.edges = [
            type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
            type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(),
            type('Edge', (object,), {'vertex_a': 'c', 'vertex_b': 'a'})()
        ]
        # All vertices (a, b, c) should have degree 2.
        assert self.graph.check_regular_graph() is True

    def test_regular_graph_k4_complete_graph(self):
        """Test case: A complete graph K4 is 3-regular."""
        self.graph.vertices = {'a': 'a', 'b': 'b', 'c': 'c', 'd': 'd'}
        self.graph.edges = [
            # Edges for K4 (6 edges)
            type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
            type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'c'})(),
            type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'd'})(),
            type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(),
            type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'd'})(),
            type('Edge', (object,), {'vertex_a': 'c', 'vertex_b': 'd'})()
        ]
        # All vertices should have degree 3.
        assert self.graph.check_regular_graph() is True

    def test_non_regular_graph_unequal_degrees(self):
        """Test case: A simple path graph (P4) is not regular (degrees 1, 2, 2, 1)."""
        self.graph.vertices = {'a': 'a', 'b': 'b', 'c': 'c', 'd': 'd'}
        # Edges: a-b, b-c, c-d
        self.graph.edges = [
            type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
            type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(),
            type('Edge', (object,), {'vertex_a': 'c', 'vertex_b': 'd'})()
        ]
        # Degrees: a=1, b=2, c=2, d=1. Not all equal.
        assert self.graph.check_regular_graph() is False

    def test_non_regular_graph_isolated_vertex(self):
        """Test case: Graph with an isolated vertex and connected components."""
        # Component 1: a-b (degree 1, 1)
        # Component 2: Isolated c (degree 0)
        self.graph.vertices = {'a': 'a', 'b': 'b', 'c': 'c'}
        self.graph.edges = [
            type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})()
        ]
        # Degrees: a=1, b=1, c=0. Not all equal.
        assert self.graph.check_regular_graph() is False

    def test_complex_non_regular_graph(self):
        """Test case: A complex structure with varying degrees."""
        self.graph.vertices = {'v1': 'v1', 'v2': 'v2', 'v3': 'v3', 'v4': 'v4'}
        # Edges: v1-v2, v1-v3, v2-v3, v3-v4
        self.graph.edges = [
            type('Edge', (object,), {'vertex_a': 'v1', 'vertex_b': 'v2'})(), # v1:1, v2:1
            type('Edge', (object,), {'vertex_a': 'v1', 'vertex_b': 'v3'})(), # v1:2, v3:1
            type('Edge', (object,), {'vertex_a': 'v2', 'vertex_b': 'v3'})(), # v2:2, v3:2
            type('Edge', (object,), {'vertex_a': 'v3', 'vertex_b': 'v4'})()  # v3:3, v4:1
        ]
        # Degrees: v1=2, v2=2, v3=3, v4=1. Not regular.
        assert self.graph.check_regular_graph() is False

    def test_regular_graph_with_isolated_vertices(self):
        """Test case: A graph with one component (e.g., K2) and isolated vertices."""
        self.graph.vertices = {'a': 'a', 'b': 'b', 'c': 'c'}
        # Component: a-b (degree 1, 1)
        self.graph.edges = [
            type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})()
        ]
        # Degrees: a=1, b=1, c=0. NOT REGULAR.
        assert self.graph.check_regular_graph() is False

    def test_all_isolated_vertices_is_regular(self):
        """Test case: Graph with multiple isolated vertices is regular (degree 0)."""
        self.graph.vertices = {'v1': 'v1', 'v2': 'v2', 'v3': 'v3'}
        self.graph.edges = []
        # Degrees: v1=0, v2=0, v3=0. Regular.
        assert self.graph.check_regular_graph() is True
