import pytest
from py_graph_t.Graph import Graph

class TestGraphHasCycle:
    """
    Unit tests for Graph.has_cycle() method.
    """

    def setup_method(self):
        """Initialize a fresh graph before each test."""
        self.graph = Graph()

    def test_no_cycle_linear_graph(self):
        """Test a simple path (acyclic)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("B", "C")
        assert self.graph.has_cycle() is False

    def test_no_cycle_tree_structure(self):
        """Test a tree structure (acyclic, complex)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("A", "C")
        self.graph.add_edge("B", "D")
        assert self.graph.has_cycle() is False

    def test_empty_graph(self):
        """Test an empty graph."""
        assert self.graph.has_cycle() is False

    def test_simple_cycle_c3(self):
        """Test a triangle (C3 cycle)."""
        self.graph.add_vertex("1")
        self.graph.add_vertex("2")
        self.graph.add_vertex("3")
        self.graph.add_edge("1", "2")
        self.graph.add_edge("2", "3")
        self.graph.add_edge("3", "1") # Closing the loop
        assert self.graph.has_cycle() is True

    def test_longer_cycle_c4(self):
        """Test a square (C4 cycle)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("B", "C")
        self.graph.add_edge("C", "D")
        self.graph.add_edge("D", "A") # Closing the loop
        assert self.graph.has_cycle() is True

    def test_self_loop_detection(self):
        """Test detection of a self-loop (must return True)."""
        self.graph.add_vertex("X")
        # Assuming add_edge handles self-loops correctly for cycle detection
        self.graph.add_edge("X", "X")
        assert self.graph.has_cycle() is True

    def test_disconnected_acyclic_components(self):
        """Test multiple disconnected components, none containing a cycle."""
        # Component 1 (Path)
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_edge("A", "B")

        # Component 2 (Isolated vertex)
        self.graph.add_vertex("C")

        # Component 3 (Path)
        self.graph.add_vertex("D")
        self.graph.add_vertex("E")
        self.graph.add_edge("D", "E")

        assert self.graph.has_cycle() is False

    def test_disconnected_with_cycle(self):
        """Test graph with disconnected components, where one has a cycle."""
        # Component 1 (Acyclic path)
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_edge("A", "B")

        # Component 2 (Cycle)
        self.graph.add_vertex("X")
        self.graph.add_vertex("Y")
        self.graph.add_vertex("Z")
        self.graph.add_edge("X", "Y")
        self.graph.add_edge("Y", "Z")
        self.graph.add_edge("Z", "X") # Cycle closes

        assert self.graph.has_cycle() is True

    def test_complex_graph_with_cycle(self):
        """Test a complex graph where a cycle exists deep within the structure."""
        # A -> B -> C (Path)
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("B", "C")

        # D -> E -> F -> D (Cycle)
        self.graph.add_vertex("D")
        self.graph.add_vertex("E")
        self.graph.add_vertex("F")
        self.graph.add_edge("D", "E")
        self.graph.add_edge("E", "F")
        self.graph.add_edge("F", "D")

        # Connect B to D (ensuring DFS coverage)
        self.graph.add_edge("B", "D")

        assert self.graph.has_cycle() is True
