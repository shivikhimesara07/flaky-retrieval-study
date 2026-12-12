import pytest
# Assuming the necessary dependencies are available in the environment
# We need the Graph class and a mock/actual implementation of SimpleEdge structure
# Since SimpleEdge is not provided, we must assume its structure based on the usage pattern.
from py_graph_t.Graph import Graph

# Mocking the SimpleEdge structure for independent testing,
# as the Graph class relies on this structure to function.
class MockVertex:
    def __init__(self, value):
        self.value = value

class MockSimpleEdge:
    def __init__(self, vertex_a, vertex_b):
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b

class TestGraphIsTerminal:
    """
    Tests for the Graph.is_terminal method.
    """

    def setup_method(self):
        """Setup a base graph and necessary edge structure for tests."""
        self.graph = Graph()

        # Create mock vertices
        self.v1 = MockVertex("A")
        self.v2 = MockVertex("B")
        self.v3 = MockVertex("C")

        # Create a mock edge connecting A and B
        self.edge_ab = MockSimpleEdge(self.v1, self.v2)

    def test_terminal_match_vertex_a(self):
        """
        Test case where the value matches the first vertex (vertex_a).
        Expected result: True
        """
        # Test using vertex "A"
        result = self.graph.is_terminal(self.edge_ab, "A")
        assert result is True

    def test_terminal_match_vertex_b(self):
        """
        Test case where the value matches the second vertex (vertex_b).
        Expected result: True
        """
        # Test using vertex "B"
        result = self.graph.is_terminal(self.edge_ab, "B")
        assert result is True

    def test_not_terminal_mismatch(self):
        """
        Test case where the value does not match either terminal vertex.
        Expected result: False
        """
        # Test using vertex "Z"
        result = self.graph.is_terminal(self.edge_ab, "Z")
        assert result is False

    def test_terminal_single_node_edge(self):
        """
        Test case where the edge structure implies a self-loop (though the logic
        should still hold for the two defined endpoints).
        """
        # Create a self-loop edge (A -> A)
        self.edge_aa = MockSimpleEdge(self.v1, self.v1)

        # Test matching A
        result_a = self.graph.is_terminal(self.edge_aa, "A")
        assert result_a is True

        # Test mismatch
        result_z = self.graph.is_terminal(self.edge_aa, "Z")
        assert result_z is False
