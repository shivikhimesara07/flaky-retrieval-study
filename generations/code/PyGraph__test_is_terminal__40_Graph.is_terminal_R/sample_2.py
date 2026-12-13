import pytest
from py_graph_t.Graph import Graph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex
# Note: We do not need to import exceptions here as the method under test 
# does not raise them, but we rely on the components being available.


@pytest.fixture
def setup_graph():
    """
    Sets up a basic graph structure for testing is_terminal.
    """
    g = Graph()
    
    # Define vertices
    v1 = SimpleVertex(value="a")
    v2 = SimpleVertex(value="b")
    v3 = SimpleVertex(value="c")
    
    # Define a standard edge (a -> b)
    e_standard = SimpleEdge(vertex_a=v1, vertex_b=v2, name="e_standard")
    
    # Define a loop edge (a -> a)
    e_loop = SimpleEdge(vertex_a=v1, vertex_b=v1, name="e_loop")
    
    return g, v1, v2, v3, e_standard, e_loop


class TestGraphIsTerminal:
    
    def test_terminal_at_start_vertex(self, setup_graph):
        """
        Tests that is_terminal returns True when the value matches vertex_a.
        """
        g, v1, v2, _, e_standard, _ = setup_graph
        
        # Check if 'a' is a terminal for the a->b edge
        result = g.is_terminal(e_standard, v1.value)
        assert result is True
        
    def test_terminal_at_end_vertex(self, setup_graph):
        """
        Tests that is_terminal returns True when the value matches vertex_b.
        """
        g, v1, v2, _, e_standard, _ = setup_graph
        
        # Check if 'b' is a terminal for the a->b edge
        result = g.is_terminal(e_standard, v2.value)
        assert result is True
        
    def test_not_terminal_vertex(self, setup_graph):
        """
        Tests that is_terminal returns False when the value matches neither vertex.
        """
        g, v1, v2, v3, e_standard, _ = setup_graph
        
        # Check if 'c' (which is not 'a' or 'b') is a terminal for the a->b edge
        result = g.is_terminal(e_standard, v3.value)
        assert result is False

    def test_is_terminal_on_loop_edge(self, setup_graph):
        """
        Tests that is_terminal correctly handles a loop (A=B).
        """
        g, v1, _, _, _, e_loop = setup_graph
        
        # Check if 'a' is a terminal for the a->a edge
        result = g.is_terminal(e_loop, v1.value)
        assert result is True

    def test_is_terminal_with_nonexistent_vertex_value(self, setup_graph):
        """
        Tests the case where the provided value does not correspond to any known vertex.
        """
        g, v1, _, _, e_standard, _ = setup_graph
        
        # Check if 'z' (not 'a' or 'b') is a terminal for the a->b edge
        result = g.is_terminal(e_standard, "z")
        assert result is False
