import pytest
from py_graph_t.Graph import Graph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex
# Assuming necessary exceptions are not needed for basic functionality testing
# from py_graph_t.exceptions.SimpleGraphException import ...

@pytest.fixture
def setup_graph():
    """Fixture to provide a minimal graph structure needed for testing."""
    g = Graph()
    return g

def create_test_edge(v_a_value, v_b_value):
    """Helper function to manually construct a SimpleEdge."""
    v_a = SimpleVertex(v_a_value)
    v_b = SimpleVertex(v_b_value)
    
    # SimpleEdge likely takes two vertices
    edge = SimpleEdge(v_a, v_b)
    return edge

class TestGraphIsTerminal:

    def test_is_terminal_matches_vertex_a(self, setup_graph):
        """Test case where the value matches the first vertex (A)."""
        # Setup: Edge A -> B
        edge = create_test_edge("a", "b")
        
        # Test: Check for 'a'
        result = setup_graph.is_terminal(edge, "a")
        assert result is True

    def test_is_terminal_matches_vertex_b(self, setup_graph):
        """Test case where the value matches the second vertex (B)."""
        # Setup: Edge A -> B
        edge = create_test_edge("a", "b")
        
        # Test: Check for 'b'
        result = setup_graph.is_terminal(edge, "b")
        assert result is True

    def test_is_terminal_no_match(self, setup_graph):
        """Test case where the value does not match either endpoint."""
        # Setup: Edge A -> B
        edge = create_test_edge("a", "b")
        
        # Test: Check for 'c'
        result = setup_graph.is_terminal(edge, "c")
        assert result is False

    def test_is_terminal_loop_edge_match(self, setup_graph):
        """Test case for a loop edge (A -> A), matching the vertex."""
        # Setup: Loop Edge A -> A
        edge = create_test_edge("a", "a")
        
        # Test: Check for 'a'
        result = setup_graph.is_terminal(edge, "a")
        assert result is True

    def test_is_terminal_loop_edge_no_match(self, setup_graph):
        """Test case for a loop edge (A -> A), checking a non-endpoint vertex."""
        # Setup: Loop Edge A -> A
        edge = create_test_edge("a", "a")
        
        # Test: Check for 'b'
        result = setup_graph.is_terminal(edge, "b")
        assert result is False
