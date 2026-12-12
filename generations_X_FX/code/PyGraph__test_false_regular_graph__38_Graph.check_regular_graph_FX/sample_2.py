import pytest
from py_graph_t.Graph import Graph

class TestGraphCheckRegularGraph:
    """
    Tests for Graph.check_regular_graph()
    """

    def setup_method(self):
        """Initializes a fresh Graph object before each test."""
        self.graph = Graph()

    # --- Tests for Regular Graphs (Should return True) ---

    def test_empty_graph_is_regular(self):
        """Test case: A graph with vertices but no edges is regular (degree 0)."""
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        assert self.graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self):
        """Test case: A graph with one vertex and no edges is regular (degree 0)."""
        self.graph.add_vertex("a")
        assert self.graph.check_regular_graph() is True

    def test_complete_graph_k3_is_regular(self):
        """Test case: A triangle (K3) is 2-regular."""
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")
        # Assuming add_edge correctly populates self.edges with objects having vertex_a/vertex_b
        self.graph.add_edge("a", "b")
        self.graph.add_edge("b", "c")
        self.graph.add_edge("c", "a")
        assert self.graph.check_regular_graph() is True

    def test_disjoint_edge_set_is_regular(self):
        """Test case: Two separate edges (A-B, C-D) results in a 1-regular graph."""
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")
        self.graph.add_vertex("d")

        self.graph.add_edge("a", "b")
        self.graph.add_edge("c", "d")

        assert self.graph.check_regular_graph() is True

    def test_large_regular_graph_is_regular(self):
        """Test case: A simple cycle graph (C4) is 2-regular."""
        self.graph.add_vertex("1")
        self.graph.add_vertex("2")
        self.graph.add_vertex("3")
        self.graph.add_vertex("4")

        self.graph.add_edge("1", "2")
        self.graph.add_edge("2", "3")
        self.graph.add_edge("3", "4")
        self.graph.add_edge("4", "1")

        assert self.graph.check_regular_graph() is True


    # --- Tests for Non-Regular Graphs (Should return False) ---

    def test_graph_with_unequal_degrees_is_not_regular(self):
        """Test case: A path graph P3 (A-B-C) is not regular (degrees 1, 2, 1)."""
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")

        self.graph.add_edge("a", "b")
        self.graph.add_edge("b", "c")

        # Degrees: a=1, b=2, c=1. Valency set is {1, 2}.
        assert self.graph.check_regular_graph() is False

    def test_star_graph_is_not_regular(self):
        """Test case: A star graph (center connected to multiple leaves) is not regular."""
        self.graph.add_vertex("center")
        self.graph.add_vertex("l1")
        self.graph.add_vertex("l2")
        self.graph.add_vertex("l3")

        self.graph.add_edge("center", "l1")
        self.graph.add_edge("center", "l2")
        self.graph.add_edge("center", "l3")

        # Degrees: center=3, l1=1, l2=1, l3=1. Valency set is {3, 1}.
        assert self.graph.check_regular_graph() is False

    def test_complex_unequal_degrees(self):
        """Test case: A graph with mixed degrees (e.g., 1, 2, 3)."""
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("c")
        self.graph.add_vertex("d")

        # A is connected to B, C, D (Degree 3)
        self.graph.add_edge("a", "b")
        self.graph.add_edge("a", "c")
        self.graph.add_edge("a", "d")

        # B, C, D are connected to A (Degree 1)
        # Degrees: a=3, b=1, c=1, d=1.
        assert self.graph.check_regular_graph() is False
