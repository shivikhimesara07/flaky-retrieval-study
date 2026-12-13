import pytest
from py_graph_t.Graph import Graph

# --- Mocking Dependencies for isolated testing ---
# Since the provided context doesn't include SimpleEdge or its associated Vertex objects,
# we must define minimal structures that satisfy the requirements of Graph.is_terminal.

class MockVertex:
    """A minimal mock object representing a vertex used by SimpleEdge."""
    def __init__(self, value):
        self.value = value

class SimpleEdge:
    """A minimal mock object representing an edge."""
    def __init__(self, vertex_a: MockVertex, vertex_b: MockVertex):
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b
# ------------------------------------------------

class TestGraphIsTerminal:
    """
    Tests for the Graph.is_terminal method.
    This method checks if a given vertex value is one of the endpoints of an edge.
    """
    
    def setup_method(self):
        # Initialize a fresh Graph instance before each test
        self.graph = Graph()

    def test_is_terminal_matches_vertex_a(self):
        """Test case where the input value matches the start vertex (A)."""
        
        # Setup: Create vertices and an edge
        vertex_a = MockVertex("target_a")
        vertex_b = MockVertex("other")
        edge = SimpleEdge(vertex_a, vertex_b)
        
        # Test: Check if the target vertex is terminal
        result = self.graph.is_terminal(edge, "target_a")
        assert result is True

    def test_is_terminal_matches_vertex_b(self):
        """Test case where the input value matches the end vertex (B)."""
        
        # Setup: Create vertices and an edge
        vertex_a = MockVertex("other")
        vertex_b = MockVertex("target_b")
        edge = SimpleEdge(vertex_a, vertex_b)
        
        # Test: Check if the target vertex is terminal
        result = self.graph.is_terminal(edge, "target_b")
        assert result is True

    def test_is_terminal_does_not_match_either_vertex(self):
        """Test case where the input value is not an endpoint of the edge."""
        
        # Setup: Create vertices and an edge
        vertex_a = MockVertex("a")
        vertex_b = MockVertex("b")
        edge = SimpleEdge(vertex_a, vertex_b)
        
        # Test: Check a third, non-existent vertex
        result = self.graph.is_terminal(edge, "c")
        assert result is False

    def test_is_terminal_handles_self_loop(self):
        """Test case where the edge connects a vertex to itself (A == B)."""
        
        target_value = "loop_node"
        
        # Setup: Create a self-loop edge
        vertex_a = MockVertex(target_value)
        vertex_b = MockVertex(target_value)
        edge = SimpleEdge(vertex_a, vertex_b)
        
        # Test 1: Should be True
        result_match = self.graph.is_terminal(edge, target_value)
        assert result_match is True

        # Test 2: A non-matching value should still return False
        non_matching_value = "other"
        result_no_match = self.graph.is_terminal(edge, non_matching_value)
        assert result_no_match is False
