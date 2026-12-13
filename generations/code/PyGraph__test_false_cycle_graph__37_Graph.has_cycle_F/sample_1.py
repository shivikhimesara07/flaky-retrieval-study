import pytest
from py_graph_t.Graph import Graph
# Note: We assume the Graph class has methods like add_vertex and add_edge
# that correctly populate self.vertices and self.edges in a manner
# compatible with the internal cycle detection logic.

class TestGraphHasCycle:
    """
    Tests for Graph.has_cycle()
    """

    def setup_graph(self, vertices, edges):
        """Helper to initialize a graph state."""
        graph = Graph()
        # Manually setting up vertices and edges for testing scenarios
        graph.vertices = {v: True for v in vertices}
        
        # Edges are expected to be stored in a list, likely as (u, v)
        graph.edges = edges
        return graph

    def test_empty_graph(self):
        """Test case where the graph has no vertices and no edges."""
        graph = Graph()
        assert graph.has_cycle() is False

    def test_single_vertex_graph(self):
        """Test case where the graph has one vertex but no edges."""
        graph = Graph()
        graph.vertices = {"A": True}
        assert graph.has_cycle() is False

    def test_acyclic_linear_graph(self):
        """Test a simple Directed Acyclic Graph (DAG): A -> B -> C."""
        # Edges: A->B, B->C
        edges = [("A", "B"), ("B", "C")]
        graph = self.setup_graph(["A", "B", "C"], edges)
        assert graph.has_cycle() is False

    def test_simple_cycle_detection(self):
        """Test a clear cycle: A -> B -> C -> A."""
        # Edges: A->B, B->C, C->A
        edges = [("A", "B"), ("B", "C"), ("C", "A")]
        graph = self.setup_graph(["A", "B", "C"], edges)
        assert graph.has_cycle() is True

    def test_cycle_in_disconnected_component(self):
        """
        Test a graph where one component is a cycle (A-B-A) and another is
        a separate acyclic path (X->Y).
        """
        # Edges: A->B, B->A (Cycle), X->Y (Acyclic)
        edges = [("A", "B"), ("B", "A"), ("X", "Y")]
        graph = self.setup_graph(["A", "B", "X", "Y"], edges)
        assert graph.has_cycle() is True

    def test_no_cycle_multiple_components(self):
        """Test a graph with multiple disconnected components, all of which are acyclic."""
        # Edges: A->B (Path 1), X->Y (Path 2)
        edges = [("A", "B"), ("X", "Y")]
        graph = self.setup_graph(["A", "B", "X", "Y"], edges)
        assert graph.has_cycle() is False

    def test_self_loop_detection(self):
        """Test the specific case where a vertex points to itself (A -> A)."""
        # Edges: A->A
        edges = [("A", "A")]
        graph = self.setup_graph(["A"], edges)
        # The docstring explicitly mentions loops are detected
        assert graph.has_cycle() is True

    def test_longer_cycle(self):
        """Test a longer cycle (4 nodes: A->B->C->D->A)."""
        edges = [
            ("A", "B"),
            ("B", "C"),
            ("C", "D"),
            ("D", "A")
        ]
        graph = self.setup_graph(["A", "B", "C", "D"], edges)
        assert graph.has_cycle() is True
