import pytest
from py_graph_t.Graph import Graph

# --- Fixtures for graph creation ---

@pytest.fixture
def empty_graph():
    """Fixture providing an empty graph."""
    g = Graph()
    return g

@pytest.fixture
def acyclic_path_graph():
    """Fixture providing a simple acyclic path graph (A -> B -> C)."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "C", name="e2")
    return g

@pytest.fixture
def acyclic_disconnected_graph():
    """Fixture providing an acyclic graph with multiple components (A -> B and C)."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="e1")
    # C is isolated
    return g

@pytest.fixture
def cyclic_graph_simple():
    """Fixture providing a simple cycle (A -> B -> A)."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "A", name="e2")
    return g

@pytest.fixture
def cyclic_graph_complex():
    """Fixture providing a complex cycle (A -> B -> C -> A)."""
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
    """Fixture providing a graph with a self-loop (A -> A)."""
    g = Graph()
    g.add_vertex("A")
    g.add_edge("A", "A", name="loop")
    return g

@pytest.fixture
def graph_complex_with_self_loop():
    """Fixture providing a graph with both a cycle and a self-loop."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "C", name="e2")
    g.add_edge("C", "A", name="e3") # Cycle A-B-C-A
    g.add_edge("A", "A", name="loop") # Self loop
    return g


class TestGraphHasCycle:

    def test_empty_graph_has_no_cycle(self, empty_graph):
        """Test that an empty graph has no cycles."""
        assert empty_graph.has_cycle() is False

    def test_acyclic_path_graph_has_no_cycle(self, acyclic_path_graph):
        """Test a simple linear graph (A -> B -> C) has no cycles."""
        assert acyclic_path_graph.has_cycle() is False

    def test_acyclic_disconnected_graph_has_no_cycle(self, acyclic_disconnected_graph):
        """Test a graph with multiple components but no cycles."""
        assert acyclic_disconnected_graph.has_cycle() is False

    def test_simple_cycle_is_detected(self, cyclic_graph_simple):
        """Test detection of a simple two-node cycle (A -> B -> A)."""
        assert cyclic_graph_simple.has_cycle() is True

    def test_complex_cycle_is_detected(self, cyclic_graph_complex):
        """Test detection of a longer cycle (A -> B -> C -> A)."""
        assert cyclic_graph_complex.has_cycle() is True

    def test_graph_with_self_loop_is_detected(self, graph_with_self_loop):
        """Test detection of a self-loop (A -> A)."""
        assert graph_with_self_loop.has_cycle() is True

    def test_complex_graph_with_both_cycle_and_self_loop(self, graph_complex_with_self_loop):
        """Test detection when both a cycle and a self-loop exist."""
        assert graph_complex_with_self_loop.has_cycle() is True

    def test_cycle_is_removed_correctly_and_status_updates(self, cyclic_graph_simple):
        """Test that removing the cycle edge resolves the cycle status."""
        # Start state: Cyclic
        assert cyclic_graph_simple.has_cycle() is True

        # Remove one edge of the cycle (B -> A)
        # Note: We assume delete_edge works by name/target
        cyclic_graph_simple.delete_edge("B", "A")
        
        # End state: A -> B is left, but B -> A is gone (Acyclic)
        assert cyclic_graph_simple.has_cycle() is False

    def test_removing_all_edges_from_a_cycle_makes_it_acyclic(self, cyclic_graph_simple):
        """Test that after clearing all edges, the graph is acyclic."""
        assert cyclic_graph_simple.has_cycle() is True
        
        # Assume we can clear edges safely for this test
        cyclic_graph_simple.edges = []
        
        # The vertices remain, but the graph is now acyclic
        assert cyclic_graph_simple.has_cycle() is False
