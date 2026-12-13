import pytest
from py_graph_t.Graph import Graph

class TestGraphHasCycle:
    """
    Unit tests for the Graph.has_cycle method.
    """

    def setup_acyclic_graph(self):
        """Helper to create a simple acyclic path A -> B -> C."""
        g = Graph()
        # Assume add_vertex and add_edge exist and function correctly
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_vertex("C")
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        return g

    def setup_cyclic_graph_simple(self):
        """Helper to create a simple cycle A -> B -> A."""
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_edge("A", "B")
        g.add_edge("B", "A")
        return g

    def setup_cyclic_graph_longer(self):
        """Helper to create a longer cycle A -> B -> C -> A."""
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_vertex("C")
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        g.add_edge("C", "A")
        return g

    def setup_self_loop_graph(self):
        """Helper to create a graph with a self-loop A -> A."""
        g = Graph()
        g.add_vertex("A")
        # Assuming the implementation handles self-loops via add_edge
        g.add_edge("A", "A")
        return g

    def test_empty_graph_has_no_cycle(self):
        """Test case 1: An empty graph should have no cycle."""
        g = Graph()
        assert g.has_cycle() is False

    def test_acyclic_path_graph_has_no_cycle(self):
        """Test case 2: A linear, acyclic graph (a path) should have no cycle."""
        g = self.setup_acyclic_graph()
        assert g.has_cycle() is False

    def test_simple_cycle_is_detected(self):
        """Test case 3: A simple cycle (A -> B -> A) should be detected."""
        g = self.setup_cyclic_graph_simple()
        assert g.has_cycle() is True

    def test_longer_cycle_is_detected(self):
        """Test case 4: A longer cycle (A -> B -> C -> A) should be detected."""
        g = self.setup_cyclic_graph_longer()
        assert g.has_cycle() is True

    def test_self_loop_is_detected(self):
        """Test case 5: A self-loop (A -> A) should be detected as a cycle."""
        g = self.setup_self_loop_graph()
        assert g.has_cycle() is True

    def test_disconnected_components_with_cycles(self):
        """
        Test case 6: Graph containing multiple components, one of which has a cycle.
        (Requires manual construction simulation, relying on graph structure)
        """
        g = Graph()
        # Component 1: A -> B (Acyclic)
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_edge("A", "B")

        # Component 2: C -> D -> C (Cyclic)
        g.add_vertex("C")
        g.add_vertex("D")
        g.add_edge("C", "D")
        g.add_edge("D", "C")

        # The method should find the cycle in the second component
        assert g.has_cycle() is True
