import pytest
from py_graph_t.Graph import Graph

class TestGraphIsTerminal:
    
    def setup_method(self):
        # Initialize the Graph
        self.graph = Graph()
        
        # Setup vertices and an edge
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        
        # Create an edge (the add_edge method should return the SimpleEdge object)
        # We assume the underlying implementation works like the example provided.
        self.edge = self.graph.add_edge("A", "B", "AB")

    def test_is_terminal_match_vertex_a(self):
        """
        Tests if is_terminal returns True when the provided value matches vertex_a.
        """
        # Check if 'A' is a terminal of the edge
        assert self.graph.is_terminal(self.edge, 'A') is True

    def test_is_terminal_match_vertex_b(self):
        """
        Tests if is_terminal returns True when the provided value matches vertex_b.
        """
        # Check if 'B' is a terminal of the edge
        assert self.graph.is_terminal(self.edge, 'B') is True

    def test_is_terminal_no_match(self):
        """
        Tests if is_terminal returns False when the provided value is not a terminal.
        """
        # Check a vertex ('C') that is not part of the edge (A, B)
        assert self.graph.is_terminal(self.edge, 'C') is False

    def test_is_terminal_self_loop_concept(self):
        """
        Tests the behavior if the edge were between two identical vertices (simulating a loop).
        Although the definition of SimpleEdge might prevent true loops, this tests the logic flow.
        """
        self.graph.add_vertex("Z")
        # Assuming add_edge works and creates an edge object
        loop_edge = self.graph.add_edge("Z", "Z", "ZZ")
        
        # If the logic holds, both calls should return True
        assert self.graph.is_terminal(loop_edge, 'Z') is True
