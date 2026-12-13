import pytest
from py_graph_t.Graph import Graph
# Since the provided existing tests assume the existence of add_vertex and add_edge,
# we must assume they work correctly for setting up the state required by has_cycle.

@pytest.fixture
def empty_graph():
    """Fixture for an empty graph."""
    g = Graph()
    return g

@pytest.fixture
def acyclic_graph():
    """Fixture for a simple acyclic graph (a path)."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "C", name="e2")
    return g

@pytest.fixture
def cycle_graph_simple():
    """Fixture for a simple cycle (A -> B -> A)."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "A", name="e2")
    return g

@pytest.fixture
def cycle_graph_complex():
    """Fixture for a complex cycle (A -> B -> C -> A)."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "C", name="e2")
    g.add_edge("C", "A", name="e3")
    return g

@pytest.fixture
def graph_with_self_loop():
    """Fixture for a graph containing a self-loop (A -> A)."""
    g = Graph()
    g.add_vertex("A")
    g.add_edge("A", "A", name="loop")
    return g

@pytest.fixture
def forest_with_cycle():
    """Fixture for a graph consisting of an acyclic part and a cyclic part."""
    g = Graph()
    # Component 1 (Acyclic)
    g.add_vertex("X")
    g.add_vertex("Y")
    g.add_edge("X", "Y", name="e_xy")
    # Component 2 (Cyclic)
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", name="e_ab")
    g.add_edge("B", "A", name="e_ba")
    return g


class TestGraphHasCycle:
    """Tests for the Graph.has_cycle method."""

    def test_empty_graph_has_no_cycle(self, empty_graph):
        """Test that an empty graph does not have a cycle."""
        assert empty_graph.has_cycle() is False

    def test_simple_acyclic_path_has_no_cycle(self, acyclic_graph):
        """Test a linear graph (path) which is a forest."""
        assert acyclic_graph.has_cycle() is False

    def test_simple_cycle_has_cycle(self, cycle_graph_simple):
        """Test a basic cycle (A -> B -> A)."""
        assert cycle_graph_simple.has_cycle() is True

    def test_complex_cycle_has_cycle(self, cycle_graph_complex):
        """Test a cycle involving multiple vertices (A -> B -> C -> A)."""
        assert cycle_graph_complex.has_cycle() is True

    def test_self_loop_is_detected_as_a_cycle(self, graph_with_self_loop):
        """Test that a self-loop (A -> A) is correctly identified as a cycle."""
        assert graph_with_self_loop.has_cycle() is True

    def test_disconnected_components_with_cycle(self, forest_with_cycle):
        """Test that the presence of a cycle in one component is detected."""
        # The graph has X->Y (acyclic) and A->B->A (cyclic)
        assert forest_with_cycle.has_cycle() is True

    def test_cycle_is_removed_cycle_is_broken(self, cycle_graph_simple):
        """Test that deleting one edge in a cycle breaks the cycle."""
        # Start with A -> B -> A (cycle)
        assert cycle_graph_simple.has_cycle() is True

        # Delete B -> A
        cycle_graph_simple.delete_edge("B", "A")

        # Now the graph is A -> B (acyclic)
        assert cycle_graph_simple.has_cycle() is False
