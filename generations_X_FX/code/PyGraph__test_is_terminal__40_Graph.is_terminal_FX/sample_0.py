import pytest
from py_graph_t.Graph import Graph

class TestGraphIsTerminal:
    """
    Tests for the Graph.is_terminal method.
    """
    
    def setup_method(self):
        # Initialize the Graph instance
        self.graph = Graph()
        
        # Add vertices needed for testing
        self.graph.vertices["a"] = "a"
        self.graph.vertices["b"] = "b"
        self.graph.vertices["c"] = "c"
        
        # Create an edge (simulating what Graph.add_edge would return)
        # We must manually construct an object that mimics SimpleEdge
        # as the Graph class itself doesn't expose the SimpleEdge definition here.
        # Assuming the edge object has vertex_a and vertex_b attributes,
        # which in turn have a .value attribute.
        
        class MockVertex:
            def __init__(self, value):
                self.value = value
        
        class MockEdge:
            def __init__(self, v1, v2):
                self.vertex_a = MockVertex(v1)
                self.vertex_b = MockVertex(v2)

        # Create the test edge (a -> b)
        self.test_edge = MockEdge("a", "b")

    def test_is_terminal_vertex_a(self):
        """
        Test case where the queried value matches vertex_a.
        """
        # Check if 'a' is a terminal of the edge (a, b)
        result = self.graph.is_terminal(self.test_edge, 'a')
        assert result is True

    def test_is_terminal_vertex_b(self):
        """
        Test case where the queried value matches vertex_b.
        """
        # Check if 'b' is a terminal of the edge (a, b)
        result = self.graph.is_terminal(self.test_edge, 'b')
        assert result is True

    def test_is_terminal_not_terminal(self):
        """
        Test case where the queried value is not one of the edge terminals.
        """
        # Check if 'c' is a terminal of the edge (a, b)
        result = self.graph.is_terminal(self.test_edge, 'c')
        assert result is False

    def test_is_terminal_empty_graph(self):
        """
        Test case using a new graph without defined vertices (should always be False).
        """
        empty_graph = Graph()
        
        class MockVertex:
            def __init__(self, value):
                self.value = value
        
        class MockEdge:
            def __init__(self, v1, v2):
                self.vertex_a = MockVertex(v1)
                self.vertex_b = MockVertex(v2)

        test_edge = MockEdge("x", "y")
        
        # Check against a vertex not in the graph context
        result = empty_graph.is_terminal(test_edge, 'z')
        assert result is False
