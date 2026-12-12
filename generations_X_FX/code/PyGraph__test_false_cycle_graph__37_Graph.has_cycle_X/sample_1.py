import pytest
from py_graph_t.Graph import Graph

class TestGraphHasCycle:
    """
    Tests for the Graph.has_cycle method.
    """

    def setup_method(self):
        # Initialize a fresh graph for each test
        self.graph = Graph()

    # --- Positive Tests (Cycles Exist) ---

    def test_simple_cycle(self):
        """Test a basic cycle (A -> B -> A)."""
        self.graph.vertices["A"] = 1
        self.graph.vertices["B"] = 2
        self.graph.edges.append(("A", "B"))
        self.graph.edges.append(("B", "A"))
        assert self.graph.has_cycle() is True

    def test_self_loop(self):
        """Test a graph containing a self-loop (A -> A)."""
        self.graph.vertices["A"] = 1
        # Assuming the Graph structure allows representing a loop as A -> A
        self.graph.edges.append(("A", "A"))
        assert self.graph.has_cycle() is True

    def test_longer_cycle(self):
        """Test a cycle involving multiple nodes (A -> B -> C -> A)."""
        self.graph.vertices["A"] = 1
        self.graph.vertices["B"] = 2
        self.graph.vertices["C"] = 3
        self.graph.edges.append(("A", "B"))
        self.graph.edges.append(("B", "C"))
        self.graph.edges.append(("C", "A"))
        assert self.graph.has_cycle() is True

    def test_complex_cycle_multiple_paths(self):
        """Test a graph with overlapping structures and a definite cycle."""
        self.graph.vertices["1"] = 1
        self.graph.vertices["2"] = 2
        self.graph.vertices["3"] = 3
        self.graph.vertices["4"] = 4

        # Cycle: 1 -> 2 -> 3 -> 1
        self.graph.edges.append(("1", "2"))
        self.graph.edges.append(("2", "3"))
        self.graph.edges.append(("3", "1"))

        # Non-cyclic path attached: 1 -> 4
        self.graph.edges.append(("1", "4"))

        assert self.graph.has_cycle() is True

    # --- Negative Tests (Acyclic Graphs) ---

    def test_no_cycle_dag(self):
        """Test a simple Directed Acyclic Graph (DAG)."""
        self.graph.vertices["A"] = 1
        self.graph.vertices["B"] = 2
        self.graph.vertices["C"] = 3

        # A -> B -> C (Linear)
        self.graph.edges.append(("A", "B"))
        self.graph.edges.append(("B", "C"))

        # A -> C (Fork)
        self.graph.edges.append(("A", "C"))

        assert self.graph.has_cycle() is False

    def test_no_cycle_disconnected_nodes(self):
        """Test a graph with nodes but no edges (must be acyclic)."""
        self.graph.vertices["A"] = 1
        self.graph.vertices["B"] = 2
        self.graph.vertices["C"] = 3

        assert self.graph.has_cycle() is False

    def test_no_cycle_disconnected_components_all_dag(self):
        """Test a graph with multiple disconnected components, all being DAGs."""
        # Component 1: A -> B
        self.graph.vertices["A"] = 1
        self.graph.vertices["B"] = 2
        self.graph.edges.append(("A", "B"))

        # Component 2: X -> Y
        self.graph.vertices["X"] = 1
        self.graph.vertices["Y"] = 2
        self.graph.edges.append(("X", "Y"))

        assert self.graph.has_cycle() is False

    # --- Edge Case Tests ---

    def test_empty_graph(self):
        """Test an empty graph (no vertices, no edges)."""
        assert self.graph.has_cycle() is False

    def test_single_node_no_loop(self):
        """Test a graph with only one node, no loop."""
        self.graph.vertices["A"] = 1
        assert self.graph.has_cycle() is False

    def test_single_node_with_loop(self):
        """Test a graph with one node and a self-loop."""
        self.graph.vertices["A"] = 1
        self.graph.edges.append(("A", "A"))
        assert self.graph.has_cycle() is True
