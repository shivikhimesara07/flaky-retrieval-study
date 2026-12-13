import pytest
from py_graph_t.Graph import Graph
# Assuming SimpleVertex is available in the project environment, 
# as it is used internally by the function under test.
# If SimpleVertex was not available, this test would fail due to import errors.
# For the purpose of this test, we assume it is part of the system structure.
# Since the original implementation uses it, we must include it conceptually.
# We will mock the dependency if necessary, but follow the project style first.
# Since we cannot import SimpleVertex based on the provided context, we rely on the function being runnable.


class TestGraphCheckRegularGraph:
    """
    Tests for Graph.check_regular_graph()
    """
    
    def setup_method(self):
        """Setup a fresh Graph object before each test."""
        self.graph = Graph()

    def test_regular_graph_k3(self):
        """Test a complete graph K3 (triangle), which is 2-regular."""
        self.graph.vertices = {"a", "b", "c"}
        self.graph.edges = [
            type('SimpleVertex', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
            type('SimpleVertex', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(),
            type('SimpleVertex', (object,), {'vertex_a': 'c', 'vertex_b': 'a'})()
        ]
        # Degree of a, b, c is 2.
        assert self.graph.check_regular_graph() is True

    def test_regular_graph_c4(self):
        """Test a cycle graph C4, which is 2-regular."""
        self.graph.vertices = {"1", "2", "3", "4"}
        self.graph.edges = [
            type('SimpleVertex', (object,), {'vertex_a': '1', 'vertex_b': '2'})(),
            type('SimpleVertex', (object,), {'vertex_a': '2', 'vertex_b': '3'})(),
            type('SimpleVertex', (object,), {'vertex_a': '3', 'vertex_b': '4'})(),
            type('SimpleVertex', (object,), {'vertex_a': '4', 'vertex_b': '1'})()
        ]
        # Degree of 1, 2, 3, 4 is 2.
        assert self.graph.check_regular_graph() is True

    def test_non_regular_graph_path_p4(self):
        """Test a path graph P4, which has vertices with degrees 1 and 2."""
        self.graph.vertices = {"a", "b", "c", "d"}
        self.graph.edges = [
            type('SimpleVertex', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(), # a: 1, b: 1
            type('SimpleVertex', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(), # b: 2, c: 1
            type('SimpleVertex', (object,), {'vertex_a': 'c', 'vertex_b': 'd'})()  # c: 2, d: 1
        ]
        # Degrees: a=1, b=2, c=2, d=1. Not all equal.
        assert self.graph.check_regular_graph() is False

    def test_star_graph_non_regular(self):
        """Test a star graph (central vertex degree > 1, leaves degree 1)."""
        self.graph.vertices = {"center", "l1", "l2", "l3"}
        self.graph.edges = [
            type('SimpleVertex', (object,), {'vertex_a': 'center', 'vertex_b': 'l1'})(),
            type('SimpleVertex', (object,), {'vertex_a': 'center', 'vertex_b': 'l2'})(),
            type('SimpleVertex', (object,), {'vertex_a': 'center', 'vertex_b': 'l3'})()
        ]
        # Degrees: center=3, l1=1, l2=1, l3=1. Not all equal.
        assert self.graph.check_regular_graph() is False

    def test_empty_graph(self):
        """Test an empty graph (no vertices, no edges). Vacuously regular."""
        self.graph.vertices = {}
        self.graph.edges = []
        assert self.graph.check_regular_graph() is True

    def test_single_vertex_graph(self):
        """Test a graph with one vertex and no edges (0-regular)."""
        self.graph.vertices = {"a"}
        self.graph.edges = []
        # Degree is 0.
        assert self.graph.check_regular_graph() is True

    def test_disconnected_vertices_regular_zero(self):
        """Test a graph where all vertices exist but have no edges (0-regular)."""
        self.graph.vertices = {"a", "b", "c"}
        self.graph.edges = []
        # Degrees: a=0, b=0, c=0.
        assert self.graph.check_regular_graph() is True

    def test_mixed_degrees_non_regular(self):
        """Test a graph where some vertices are isolated and others have edges."""
        self.graph.vertices = {"a", "b", "c"}
        # a and b form an edge
        self.graph.edges = [
            type('SimpleVertex', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})()
        ]
        # Degrees: a=1, b=1, c=0. Not all equal.
        assert self.graph.check_regular_graph() is False
