import pytest
from py_graph_t.Graph import Graph

# --- Mocking necessary dependencies for Graph.is_terminal ---
# Since the full implementation of SimpleEdge and its vertices is not available,
# we create minimal classes that mimic the structure required by is_terminal:
# edge.vertex_a.value and edge.vertex_b.value

class MockVertex:
    def __init__(self, value):
        self.value = value

class MockEdge:
    def __init__(self, vertex_a, vertex_b):
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b
# -------------------------------------------------------------

class TestGraphTerminality:
    """Tests the Graph.is_terminal method."""

    def setup_method(self):
        self.graph = Graph()
        # Setup a standard edge for testing
        self.v1 = MockVertex("node_a")
        self.v2 = MockVertex("node_b")
        self.edge_ab = MockEdge(self.v1, self.v2)

    def test_is_terminal_matches_vertex_a(self):
        """
        Test that is_terminal returns True when the value matches vertex_a.
        """
        # Check if 'node_a' is a terminal of the edge (it is vertex_a)
        result = self.graph.is_terminal(self.edge_ab, "node_a")
        assert result is True

    def test_is_terminal_matches_vertex_b(self):
        """
        Test that is_terminal returns True when the value matches vertex_b.
        """
        # Check if 'node_b' is a terminal of the edge (it is vertex_b)
        result = self.graph.is_terminal(self.edge_ab, "node_b")
        assert result is True

    def test_is_terminal_matches_both_vertices(self):
        """
        Test that is_terminal returns True when the value matches both (though this is impossible
        for a single edge unless nodes are duplicated, we test a scenario where
        the input value matches both attributes).
        """
        # Create an edge where both vertices have the same value
        v_same_a = MockVertex("common_node")
        v_same_b = MockVertex("common_node")
        edge_same = MockEdge(v_same_a, v_same_b)

        result = self.graph.is_terminal(edge_same, "common_node")
        assert result is True

    def test_is_terminal_no_match(self):
        """
        Test that is_terminal returns False when the value does not match either terminal.
        """
        # Check for a non-existent node "node_c"
        result = self.graph.is_terminal(self.edge_ab, "node_c")
        assert result is False
