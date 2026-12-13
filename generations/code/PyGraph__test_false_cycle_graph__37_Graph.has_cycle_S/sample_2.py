import pytest
from py_graph_t.Graph import Graph
# Assuming necessary dependencies like SimpleVertex, SimpleEdge, etc., are available 
# if methods like add_vertex/add_edge are used, but we only need Graph for the tests.

# --- Fixtures for specific graph states ---

@pytest.fixture
def empty_graph():
    """Returns a graph with no vertices or edges."""
    g = Graph()
    return g

@pytest.fixture
def acyclic_linear_graph():
    """
    A simple path graph: A -> B -> C. No cycles.
    """
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "C", name="e2")
    return g

@pytest.fixture
def cyclic_graph_simple():
    """
    A simple cycle graph: A -> B -> C -> A.
    """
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
    """
    A graph containing a self-loop: A -> A.
    """
    g = Graph()
    g.add_vertex("A")
    g.add_edge("A", "A", name="self_loop")
    return g

@pytest.fixture
def graph_disconnected_and_cyclic():
    """
    A graph with multiple components:
    Component 1 (Cyclic): A -> B -> A
    Component 2 (Acyclic): C -> D
    """
    g = Graph()
    # Component 1
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "A", name="e2")
    # Component 2
    g.add_vertex("C")
    g.add_vertex("D")
    g.add_edge("C", "D", name="e3")
    return g

@pytest.fixture
def graph_single_vertex():
    """A graph containing only one vertex."""
    g = Graph()
    g.add_vertex("A")
    return g

@pytest.fixture
def graph_single_edge_acyclic():
    """A graph with exactly one edge (A -> B)."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", name="e1")
    return g

# --- Test Class ---

class TestGraphHasCycle:

    def test_has_cycle_empty_graph(self, empty_graph):
        """Test an empty graph (0 vertices, 0 edges)."""
        assert empty_graph.has_cycle() is False

    def test_has_cycle_single_vertex(self, graph_single_vertex):
        """Test a graph with only one isolated vertex."""
        assert graph_single_vertex.has_cycle() is False

    def test_has_cycle_single_edge_acyclic(self, graph_single_edge_acyclic):
        """Test a graph with one edge (A -> B), which is acyclic."""
        assert graph_single_edge_acyclic.has_cycle() is False

    def test_has_cycle_acyclic_path_graph(self, acyclic_linear_graph):
        """Test a standard linear path graph (A -> B -> C)."""
        assert acyclic_linear_graph.has_cycle() is False

    def test_has_cycle_cycle_detection(self, cyclic_graph_simple):
        """Test a graph that clearly contains a cycle (A -> B -> C -> A)."""
        assert cyclic_graph_simple.has_cycle() is True

    def test_has_cycle_self_loop_detection(self, graph_with_self_loop):
        """Test a graph where the cycle is a self-loop (A -> A)."""
        assert graph_with_self_loop.has_cycle() is True

    def test_has_cycle_disconnected_components(self, graph_disconnected_and_cyclic):
        """
        Test a graph with multiple components, where one is cyclic and others are not.
        The presence of any cycle should return True.
        """
        assert graph_disconnected_and_cyclic.has_cycle() is True

    def test_has_cycle_large_acyclic_tree(self):
        """Test a larger, complex, but acyclic graph (a tree structure)."""
        g = Graph()
        g.add_vertex("R")
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_vertex("C")
        # R -> A, R -> B, A -> C
        g.add_edge("R", "A", "e1")
        g.add_edge("R", "B", "e2")
        g.add_edge("A", "C", "e3")
        assert g.has_cycle() is False

    def test_has_cycle_complex_cyclic_graph(self):
        """Test a graph with multiple paths forming a cycle (e.g., Diamond shape)."""
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_vertex("C")
        g.add_vertex("D")
        # A -> B
        g.add_edge("A", "B", "e1")
        # A -> C
        g.add_edge("A", "C", "e2")
        # B -> D
        g.add_edge("B", "D", "e3")
        # C -> D
        g.add_edge("C", "D", "e4")
        # D -> A (The closing cycle)
        g.add_edge("D", "A", "e5")
        assert g.has_cycle() is True
