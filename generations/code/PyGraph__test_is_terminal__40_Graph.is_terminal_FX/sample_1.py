import pytest
from py_graph_t.Graph import Graph
from py_graph_t.SimpleGraph import SimpleGraph
# Note: Although the target function is in Graph, the provided examples show 
# that setup often relies on SimpleGraph methods. We will use Graph directly 
# but simulate the necessary structure.

class TestGraphIsTerminal:
    """
    Tests for Graph.is_terminal method.
    """

    def setup_method(self):
        # Initialize a Graph instance
        self.graph = Graph()
        
        # We need to simulate the edge object structure expected by the method.
        # In a real scenario, self.graph.add_edge would return this structure.
        
        # Simple helper class to mimic the expected SimpleEdge structure
        class MockVertex:
            def __init__(self, value):
                self.value = value
        
        class MockEdge:
            def __init__(self, v1, v2):
                self.vertex_a = v1
                self.vertex_b = v2

        # Setup vertices
        self.v_a = MockVertex("A")
        self.v_b = MockVertex("B")
        self.v_c = MockVertex("C")

        # Create a mock edge connecting A and B
        self.edge_ab = MockEdge(self.v_a, self.v_b)

    def test_is_terminal_matches_vertex_a(self):
        """
        Test case where the value matches the first vertex (vertex_a).
        """
        result = self.graph.is_terminal(self.edge_ab, 'A')
        assert result is True

    def test_is_terminal_matches_vertex_b(self):
        """
        Test case where the value matches the second vertex (vertex_b).
        """
        result = self.graph.is_terminal(self.edge_ab, 'B')
        assert result is True

    def test_is_terminal_matches_neither_vertex(self):
        """
        Test case where the value does not match either endpoint.
        """
        result = self.graph.is_terminal(self.edge_ab, 'C')
        assert result is False

    def test_is_terminal_edge_orientation_does_not_matter(self):
        """
        Test ensuring the function works regardless of which vertex is 'A' or 'B'
        (This implicitly tests the OR logic).
        """
        # Create a new mock edge connecting B and A
        edge_ba = MockEdge(self.v_b, self.v_a)
        
        # Test matching B (which is now vertex_a)
        assert self.graph.is_terminal(edge_ba, 'B') is True
        
        # Test matching A (which is now vertex_b)
        assert self.graph.is_terminal(edge_ba, 'A') is True

    def test_is_terminal_with_different_values(self):
        """
        Test using a different set of vertices to ensure robustness.
        """
        v_x = MockVertex("X")
        v_y = MockVertex("Y")
        edge_xy = MockEdge(v_x, v_y)

        # Match X
        assert self.graph.is_terminal(edge_xy, 'X') is True
        # Match Y
        assert self.graph.is_terminal(edge_xy, 'Y') is True
        # No match
        assert self.graph.is_terminal(edge_xy, 'Z') is False
