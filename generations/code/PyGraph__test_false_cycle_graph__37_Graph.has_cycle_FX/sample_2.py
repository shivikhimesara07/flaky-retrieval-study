import pytest
from py_graph_t.Graph import Graph

class TestGraphCycleDetection:
    """
    Tests for Graph.has_cycle() method.
    """

    def setup_method(self):
        """Initialize a fresh graph before each test."""
        self.graph = Graph()

    def test_empty_graph(self):
        """Test case for an empty graph (no vertices, no edges)."""
        assert self.graph.has_cycle() is False

    def test_graph_with_single_vertex(self):
        """Test case for a graph with only one vertex."""
        self.graph.vertices["a"] = None
        assert self.graph.has_cycle() is False

    def test_simple_acyclic_path(self):
        """Test case for a simple path (no cycles). A -> B -> C."""
        self.graph.vertices["a"] = None
        self.graph.vertices["b"] = None
        self.graph.vertices["c"] = None
        self.graph.edges.append(("a", "b"))
        self.graph.edges.append(("b", "c"))
        assert self.graph.has_cycle() is False

    def test_simple_cycle_detection(self):
        """Test case for a simple cycle. A -> B -> C -> A."""
        self.graph.vertices["a"] = None
        self.graph.vertices["b"] = None
        self.graph.vertices["c"] = None
        # Cycle
        self.graph.edges.append(("a", "b"))
        self.graph.edges.append(("b", "c"))
        self.graph.edges.append(("c", "a"))
        assert self.graph.has_cycle() is True

    def test_complex_cycle_detection_figure_eight(self):
        """Test case for a graph with multiple intersecting cycles (figure eight)."""
        # Component 1 (Cycle 1): A -> B -> C -> A
        self.graph.vertices["a"] = None
        self.graph.vertices["b"] = None
        self.graph.vertices["c"] = None
        self.graph.edges.append(("a", "b"))
        self.graph.edges.append(("b", "c"))
        self.graph.edges.append(("c", "a"))

        # Component 2 (Cycle 2, intersecting at C): C -> D -> E -> C
        self.graph.vertices["d"] = None
        self.graph.vertices["e"] = None
        self.graph.edges.append(("c", "d"))
        self.graph.edges.append(("d", "e"))
        self.graph.edges.append(("e", "c"))

        assert self.graph.has_cycle() is True

    def test_disconnected_acyclic_graph(self):
        """Test case for multiple disconnected components, none containing cycles."""
        # Component 1: A -> B
        self.graph.vertices["a"] = None
        self.graph.vertices["b"] = None
        self.graph.edges.append(("a", "b"))

        # Component 2: C
        self.graph.vertices["c"] = None

        # Component 3: D -> E
        self.graph.vertices["d"] = None
        self.graph.vertices["e"] = None
        self.graph.edges.append(("d", "e"))

        assert self.graph.has_cycle() is False

    def test_disconnected_graph_mixed_cycle_detection(self):
        """Test case where one component is cyclic, and others are not."""
        # Component 1 (Acyclic): X -> Y
        self.graph.vertices["x"] = None
        self.graph.vertices["y"] = None
        self.graph.edges.append(("x", "y"))

        # Component 2 (Cyclic): P -> Q -> P
        self.graph.vertices["p"] = None
        self.graph.vertices["q"] = None
        self.graph.edges.append(("p", "q"))
        self.graph.edges.append(("q", "p"))

        assert self.graph.has_cycle() is True

    def test_self_loop_detection(self):
        """Test case specifically for a self-loop (A -> A)."""
        self.graph.vertices["a"] = None
        # Self loop
        self.graph.edges.append(("a", "a"))
        assert self.graph.has_cycle() is True

    def test_two_vertex_cycle(self):
        """Test case for the simplest possible cycle (A <-> B)."""
        self.graph.vertices["a"] = None
        self.graph.vertices["b"] = None
        # Cycle A -> B -> A
        self.graph.edges.append(("a", "b"))
        self.graph.edges.append(("b", "a"))
        assert self.graph.has_cycle() is True
