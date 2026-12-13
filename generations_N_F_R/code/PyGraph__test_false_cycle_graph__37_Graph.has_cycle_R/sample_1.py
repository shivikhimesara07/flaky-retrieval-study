import pytest
from py_graph_t.Graph import Graph

@pytest.fixture
def empty_graph():
    """Fixture for a completely empty graph."""
    g = Graph()
    return g

@pytest.fixture
def acyclic_graph():
    """Fixture for a graph that is a forest (no cycles)."""
    g = Graph()
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    # A -> B
    g.add_edge("a", "b", name="e1")
    # C is isolated
    return g

@pytest.fixture
def graph_with_loop():
    """Fixture for a graph containing a self-loop."""
    g = Graph()
    g.add_vertex("a")
    g.add_vertex("b")
    # Loop: A -> A
    g.add_edge("a", "a", name="loop")
    return g

@pytest.fixture
def graph_with_cycle():
    """Fixture for a graph containing a simple cycle (A -> B -> A)."""
    g = Graph()
    g.add_vertex("a")
    g.add_vertex("b")
    # A -> B
    g.add_edge("a", "b", name="e1")
    # B -> A (Cycle)
    g.add_edge("b", "a", name="e2")
    return g

@pytest.fixture
def graph_complex_cycle():
    """Fixture for a graph containing a longer cycle (A -> B -> C -> A)."""
    g = Graph()
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    # A -> B
    g.add_edge("a", "b", name="e1")
    # B -> C
    g.add_edge("b", "c", name="e2")
    # C -> A (Cycle)
    g.add_edge("c", "a", name="e3")
    return g

@pytest.fixture
def graph_disconnected_cycle():
    """Fixture for a graph with multiple components, one of which has a cycle."""
    g = Graph()
    # Component 1 (Cycle): A -> B -> A
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_edge("a", "b", name="c1")
    g.add_edge("b", "a", name="c2")
    # Component 2 (Acyclic): X -> Y
    g.add_vertex("x")
    g.add_vertex("y")
    g.add_edge("x", "y", name="c3")
    return g


class TestGraphHasCycle:

    def test_empty_graph_has_no_cycle(self, empty_graph):
        """Test case: An empty graph should not have a cycle."""
        assert empty_graph.has_cycle() is False

    def test_acyclic_graph_has_no_cycle(self, acyclic_graph):
        """Test case: A graph that is a forest (linear chains, no loops) has no cycle."""
        assert acyclic_graph.has_cycle() is False

    def test_graph_with_loop_has_cycle(self, graph_with_loop):
        """Test case: A self-loop constitutes a cycle."""
        assert graph_with_loop.has_cycle() is True

    def test_graph_with_simple_cycle_has_cycle(self, graph_with_cycle):
        """Test case: A direct back edge creates a cycle."""
        assert graph_with_cycle.has_cycle() is True

    def test_graph_with_complex_cycle_has_cycle(self, graph_complex_cycle):
        """Test case: A cycle involving multiple vertices is detected."""
        assert graph_complex_cycle.has_cycle() is True

    def test_graph_disconnected_cycle_is_detected(self, graph_disconnected_cycle):
        """Test case: The cycle is found even if it exists in a disconnected component."""
        assert graph_disconnected_cycle.has_cycle() is True
