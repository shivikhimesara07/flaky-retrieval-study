import pytest
from py_graph_t.Graph import Graph

# --- Mocking necessary classes for testing context ---
# Since the full definition of SimpleEdge and Vertex are not provided, 
# we create minimal mock objects that satisfy the structure used by Graph.is_terminal.

class MockVertex:
    """A stand-in for a graph vertex object."""
    def __init__(self, value):
        self.value = value

class MockSimpleEdge:
    """A stand-in for a graph edge object."""
    def __init__(self, vertex_a, vertex_b):
        # vertex_a and vertex_b must be objects with a .value attribute
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b

# --- Test Suite ---

class TestGraphIsTerminal:
    
    @pytest.fixture
    def setup_graph(self):
        """Provides a clean Graph instance."""
        return Graph()

    def test_is_terminal_when_vertex_is_start_terminal(self, setup_graph):
        """
        Test case where the provided value matches vertex_a.
        """
        # Setup vertices
        v1 = MockVertex('A')
        v2 = MockVertex('B')
        
        # Setup edge (A -> B)
        edge = MockSimpleEdge(v1, v2)
        
        # Check if 'A' is terminal
        result = setup_graph.is_terminal(edge, 'A')
        
        assert result is True

    def test_is_terminal_when_vertex_is_end_terminal(self, setup_graph):
        """
        Test case where the provided value matches vertex_b.
        """
        # Setup vertices
        v1 = MockVertex('A')
        v2 = MockVertex('B')
        
        # Setup edge (A -> B)
        edge = MockSimpleEdge(v1, v2)
        
        # Check if 'B' is terminal
        result = setup_graph.is_terminal(edge, 'B')
        
        assert result is True

    def test_is_terminal_when_vertex_is_not_a_terminal(self, setup_graph):
        """
        Test case where the provided value does not match either endpoint.
        """
        # Setup vertices
        v1 = MockVertex('A')
        v2 = MockVertex('B')
        
        # Setup edge (A -> B)
        edge = MockSimpleEdge(v1, v2)
        
        # Check if 'C' is terminal
        result = setup_graph.is_terminal(edge, 'C')
        
        assert result is False

    def test_is_terminal_self_loop(self, setup_graph):
        """
        Test case where the edge is a self-loop (A -> A).
        The vertex 'A' should be considered terminal.
        """
        # Setup vertex
        v1 = MockVertex('A')
        
        # Setup self-loop edge (A -> A)
        edge = MockSimpleEdge(v1, v1)
        
        # Check if 'A' is terminal
        result = setup_graph.is_terminal(edge, 'A')
        
        assert result is True
        
    def test_is_terminal_empty_string_value(self, setup_graph):
        """
        Test case where the input value is an empty string.
        """
        # Setup vertices
        v1 = MockVertex('A')
        v2 = MockVertex('B')
        edge = MockSimpleEdge(v1, v2)
        
        # Check if '' is terminal
        result = setup_graph.is_terminal(edge, '')
        
        assert result is False
