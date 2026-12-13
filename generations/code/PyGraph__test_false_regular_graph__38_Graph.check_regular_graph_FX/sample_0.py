import pytest
# Assuming py_graph_t is accessible from the test runner environment
from py_graph_t.Graph import Graph 
# Note: The function implementation relies on SimpleVertex, but for testing the public method, 
# we assume the Graph object successfully constructs the required internal state.

class TestGraphCheckRegularGraph:
    """
    Tests for Graph.check_regular_graph method.
    """

    def setup_method(self):
        """Initializes a fresh Graph object before each test."""
        self.graph = Graph()

    def test_empty_graph_is_regular(self):
        """Test case for an empty graph (0 vertices, 0 edges)."""
        assert self.graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self):
        """Test case for a graph with one vertex and no edges."""
        self.graph.add_vertex("a")
        assert self.graph.check_regular_graph() is True

    def test_path_graph_is_not_regular(self):
        """Test case for P3 (a-b-c), where degrees are 1, 2, 1."""
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")
        
        # Add edges (assuming add_edge works as intended)
        self.graph.add_edge("a", "b", "e1")
        self.graph.add_edge("b", "c", "e2")
        
        # Degrees: a=1, b=2, c=1. Not regular.
        assert self.graph.check_regular_graph() is False

    def test_complete_graph_k4_is_regular(self):
        """Test case for K4 (complete graph with 4 vertices). Degree = 3."""
        vertices = ["a", "b", "c", "d"]
        for v in vertices:
            self.graph.add_vertex(v)
        
        # Add all edges
        edges = [
            ("a", "b"), ("a", "c"), ("a", "d"),
            ("b", "c"), ("b", "d"),
            ("c", "d")
        ]
        for u, v in edges:
            self.graph.add_edge(u, v, "e")
        
        # All vertices have degree 3.
        assert self.graph.check_regular_graph() is True

    def test_cycle_graph_c4_is_regular(self):
        """Test case for C4 (cycle graph with 4 vertices). Degree = 2."""
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")
        self.graph.add_vertex("d")
        
        # Add cycle edges
        self.graph.add_edge("a", "b", "e1")
        self.graph.add_edge("b", "c", "e2")
        self.graph.add_edge("c", "d", "e3")
        self.graph.add_edge("d", "a", "e4")
        
        # All vertices have degree 2.
        assert self.graph.check_regular_graph() is True

    def test_non_regular_graph_uneven_degrees(self):
        """
        Test case where some vertices have degree 1 and others have degree 2.
        (Example: Two triangles sharing one vertex).
        """
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")
        self.graph.add_vertex("d")
        self.graph.add_vertex("e")
        
        # Triangle 1: a-b-c-a (Degree 2 for a, b, c)
        self.graph.add_edge("a", "b", "e1")
        self.graph.add_edge("b", "c", "e2")
        self.graph.add_edge("c", "a", "e3")
        
        # Triangle 2: a-d-e-a (Degree 2 for d, e, but a's degree increases)
        self.graph.add_edge("a", "d", "e4")
        self.graph.add_edge("d", "e", "e5")
        self.graph.add_edge("e", "a", "e6")
        
        # Degrees: a=4, b=2, c=2, d=2, e=2. Not regular.
        assert self.graph.check_regular_graph() is False

    def test_isolated_vertices_and_edges(self):
        """
        Test case with isolated vertices and connected components.
        Degrees must be consistent across ALL vertices.
        """
        self.graph.add_vertex("a") # Isolated, degree 0
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")
        
        # Connected component b-c (Degree 1 for b, 1 for c)
        self.graph.add_edge("b", "c", "e1")
        
        # Degrees: a=0, b=1, c=1. Not regular.
        assert self.graph.check_regular_graph() is False
