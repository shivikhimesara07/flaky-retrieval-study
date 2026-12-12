import pytest
from py_graph_t.Graph import Graph
# Assuming the necessary dependencies like SimpleVertex, SimpleEdge, etc., 
# are available for context, but we only need Graph for the tests.

@pytest.fixture
def empty_graph():
    """Fixture for an empty graph (no vertices, no edges)."""
    g = Graph()
    return g

@pytest.fixture
def simple_path_graph():
    """Fixture for a simple Directed Acyclic Graph (DAG): A -> B -> C."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="ab")
    g.add_edge("B", "C", name="bc")
    return g

@pytest.fixture
def simple_cycle_graph():
    """Fixture for a simple graph containing a cycle: A -> B -> A."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", name="ab")
    g.add_edge("B", "A", name="ba")
    return g

@pytest.fixture
def self_loop_graph():
    """Fixture for a graph containing a self-loop: A -> A."""
    g = Graph()
    g.add_vertex("A")
    g.add_edge("A", "A", name="aa")
    return g

@pytest.fixture
def disconnected_dag_graph():
    """Fixture for a graph with two disconnected components, both acyclic."""
    g = Graph()
    # Component 1: A -> B
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", name="ab")
    # Component 2: X -> Y
    g.add_vertex("X")
    g.add_vertex("Y")
    g.add_edge("X", "Y", name="xy")
    return g

@pytest.fixture
def complex_cycle_graph():
    """Fixture for a longer cycle: A -> B -> C -> A."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="ab")
    g.add_edge("B", "C", name="bc")
    g.add_edge("C", "A", name="ca")
    return g


class TestGraphHasCycle:

    def test_empty_graph_is_acyclic(self, empty_graph):
        """Test that an empty graph has no cycles."""
        assert empty_graph.has_cycle() is False

    def test_single_vertex_graph_is_acyclic(self):
        """Test that a graph with only one vertex and no edges is acyclic."""
        g = Graph()
        g.add_vertex("A")
        assert g.has_cycle() is False

    def test_simple_path_graph_is_acyclic(self, simple_path_graph):
        """Test a basic DAG (A -> B -> C) is acyclic."""
        assert simple_path_graph.has_cycle() is False

    def test_disconnected_dag_graph_is_acyclic(self, disconnected_dag_graph):
        """Test a graph with multiple disconnected components, all acyclic."""
        assert disconnected_dag_graph.has_cycle() is False

    def test_simple_cycle_detection(self, simple_cycle_graph):
        """Test a direct cycle (A -> B -> A) is detected."""
        assert simple_cycle_graph.has_cycle() is True

    def test_long_cycle_detection(self, complex_cycle_graph):
        """Test a longer cycle (A -> B -> C -> A) is detected."""
        assert complex_cycle_graph.has_cycle() is True

    def test_self_loop_detection(self, self_loop_graph):
        """Test that a self-loop (A -> A) is detected as a cycle."""
        assert self_loop_graph.has_cycle() is True

    def test_complex_graph_with_multiple_cycles(self):
        """
        Test a graph structure where multiple cycles exist, ensuring True is returned.
        A -> B -> A (Cycle 1)
        A -> C -> D -> A (Cycle 2)
        """
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_vertex("C")
        g.add_vertex("D")

        # Cycle 1: A -> B -> A
        g.add_edge("A", "B", name="ab")
        g.add_edge("B", "A", name="ba")

        # Cycle 2: A -> C -> D -> A
        g.add_edge("A", "C", name="ac")
        g.add_edge("C", "D", name="cd")
        g.add_edge("D", "A", name="da")

        assert g.has_cycle() is True

    def test_modification_removes_cycle(self, simple_cycle_graph):
        """
        Test that deleting the critical edge that forms the cycle results in acyclicity.
        (A -> B -> A) -> Delete B -> A
        """
        # We must assume delete_edge exists and works correctly.
        simple_cycle_graph.delete_edge("B", "A")
        assert simple_cycle_graph.has_cycle() is False

    def test_modification_adds_cycle(self, simple_path_graph):
        """
        Test that adding a back-edge to a DAG creates a cycle.
        (A -> B -> C) -> Add C -> A
        """
        # We must assume add_edge exists and works correctly.
        simple_path_graph.add_edge("C", "A", name="ca")
        assert simple_path_graph.has_cycle() is True
