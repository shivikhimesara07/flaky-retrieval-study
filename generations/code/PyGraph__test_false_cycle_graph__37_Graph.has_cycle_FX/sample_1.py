import pytest
from py_graph_t.Graph import Graph

class TestGraphHasCycle:

    def setup_method(self):
        """Setup a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_empty_graph_no_cycle(self):
        """Test case: An empty graph should have no cycle."""
        assert self.graph.has_cycle() is False

    def test_single_vertex_no_cycle(self):
        """Test case: A graph with only one vertex should have no cycle."""
        self.graph.add_vertex("A")
        assert self.graph.has_cycle() is False

    def test_linear_chain_no_cycle(self):
        """Test case: A simple linear chain (DAG) should have no cycle."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("B", "C")
        assert self.graph.has_cycle() is False

    def test_disconnected_components_no_cycle(self):
        """Test case: Multiple disconnected components, none of which contain a cycle."""
        # Component 1: A -> B
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_edge("A", "B")

        # Component 2: C -> D
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")
        self.graph.add_edge("C", "D")

        assert self.graph.has_cycle() is False

    def test_simple_cycle_detected(self):
        """Test case: A basic triangle cycle (A -> B -> C -> A)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("B", "C")
        self.graph.add_edge("C", "A")
        assert self.graph.has_cycle() is True

    def test_longer_cycle_detected(self):
        """Test case: A cycle of length 4 (A -> B -> C -> D -> A)."""
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("B", "C")
        self.graph.add_edge("C", "D")
        self.graph.add_edge("D", "A")
        assert self.graph.has_cycle() is True

    def test_cycle_in_disconnected_component(self):
        """Test case: Cycle exists, but the graph has other acyclic components."""
        # Component 1 (Acyclic): P -> Q
        self.graph.add_vertex("P")
        self.graph.add_vertex("Q")
        self.graph.add_edge("P", "Q")

        # Component 2 (Cyclic): X -> Y -> Z -> X
        self.graph.add_vertex("X")
        self.graph.add_vertex("Y")
        self.graph.add_vertex("Z")
        self.graph.add_edge("X", "Y")
        self.graph.add_edge("Y", "Z")
        self.graph.add_edge("Z", "X")

        assert self.graph.has_cycle() is True

    def test_self_loop_detected(self):
        """Test case: A direct self-loop (A -> A) must be detected."""
        self.graph.add_vertex("A")
        # Note: Assuming add_edge handles the data structure for a loop
        self.graph.add_edge("A", "A")
        assert self.graph.has_cycle() is True

    def test_loop_and_other_cycle_detected(self):
        """Test case: Graph contains both a self-loop and a standard cycle."""
        # Standard cycle
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("B", "A") # Cycle

        # Self loop
        self.graph.add_vertex("C")
        self.graph.add_edge("C", "C") # Loop

        assert self.graph.has_cycle() is True
