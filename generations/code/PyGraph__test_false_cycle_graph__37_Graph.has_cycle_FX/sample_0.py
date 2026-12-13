import pytest
from py_graph_t.Graph import Graph

class TestGraphHasCycle:
    """Tests for Graph.has_cycle() method."""

    def setup_method(self):
        """Setup a fresh graph instance before each test."""
        self.graph = Graph()

    # --- Base Cases ---

    def test_empty_graph_no_cycle(self):
        """Test an empty graph (no vertices, no edges)."""
        assert self.graph.has_cycle() is False

    def test_single_vertex_graph_no_cycle(self):
        """Test a graph with only one vertex (no edges)."""
        self.graph.add_vertex("A")
        assert self.graph.has_cycle() is False

    def test_two_vertices_no_cycle(self):
        """Test a simple graph with two vertices and no connection."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        assert self.graph.has_cycle() is False

    # --- Acyclic Graphs (DAGs) ---

    def test_simple_path_no_cycle(self):
        """Test a simple linear path (A -> B -> C)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_edge("A", "B", "ab")
        self.graph.add_edge("B", "C", "bc")
        assert self.graph.has_cycle() is False

    def test_tree_structure_no_cycle(self):
        """Test a basic tree structure (A -> B, A -> C)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_edge("A", "B", "ab")
        self.graph.add_edge("A", "C", "ac")
        assert self.graph.has_cycle() is False

    def test_disconnected_acyclic_graph_no_cycle(self):
        """Test a graph composed of two separate, acyclic components."""
        # Component 1: A -> B
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_edge("A", "B", "ab")

        # Component 2: C
        self.graph.add_vertex("C")

        assert self.graph.has_cycle() is False

    # --- Cyclic Graphs ---

    def test_simple_cycle_detection(self):
        """Test a basic cycle (A -> B -> C -> A)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_edge("A", "B", "ab")
        self.graph.add_edge("B", "C", "bc")
        self.graph.add_edge("C", "A", "ca")
        assert self.graph.has_cycle() is True

    def test_longer_cycle_detection(self):
        """Test a longer cycle (A -> B -> C -> D -> A)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")
        self.graph.add_edge("A", "B", "ab")
        self.graph.add_edge("B", "C", "bc")
        self.graph.add_edge("C", "D", "cd")
        self.graph.add_edge("D", "A", "da")
        assert self.graph.has_cycle() is True

    # --- Self-Loop Detection ---

    def test_self_loop_detection(self):
        """Test detection of a loop (A -> A)."""
        self.graph.add_vertex("A")
        # Assuming add_edge handles self-loops
        self.graph.add_edge("A", "A", "loop")
        assert self.graph.has_cycle() is True

    # --- Complex and Mixed Cases ---

    def test_cycle_in_disconnected_graph(self):
        """Test a graph where only one component contains a cycle."""
        # Component 1 (Acyclic): P -> Q
        self.graph.add_vertex("P")
        self.graph.add_vertex("Q")
        self.graph.add_edge("P", "Q", "pq")

        # Component 2 (Cyclic): X -> Y -> X
        self.graph.add_vertex("X")
        self.graph.add_vertex("Y")
        self.graph.add_edge("X", "Y", "xy")
        self.graph.add_edge("Y", "X", "yx")

        assert self.graph.has_cycle() is True

    def test_complex_graph_with_cycle(self):
        """Test a dense graph structure containing a complex cycle."""
        # A -> B -> C -> D -> B (Cycle B-C-D-B)
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")

        # Path A to B
        self.graph.add_edge("A", "B", "ab")
        
        # Cycle start
        self.graph.add_edge("B", "C", "bc")
        self.graph.add_edge("C", "D", "cd")
        
        # Cycle closure (back edge)
        self.graph.add_edge("D", "B", "db") 
        
        assert self.graph.has_cycle() is True

    def test_complex_graph_no_cycle(self):
        """Test a complex, dense DAG structure."""
        # Structure: 1 -> 2, 1 -> 3, 2 -> 4, 3 -> 4
        self.graph.add_vertex("1")
        self.graph.add_vertex("2")
        self.graph.add_vertex("3")
        self.graph.add_vertex("4")

        self.graph.add_edge("1", "2", "12")
        self.graph.add_edge("1", "3", "13")
        self.graph.add_edge("2", "4", "24")
        self.graph.add_edge("3", "4", "34")
        
        assert self.graph.has_cycle() is False
