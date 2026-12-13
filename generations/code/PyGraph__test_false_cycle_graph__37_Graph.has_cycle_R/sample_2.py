import pytest
from py_graph_t.Graph import Graph

# NOTE: We must assume that methods like add_vertex, add_edge, and delete_edge
# exist and function correctly for the purposes of these unit tests.

@pytest.fixture
def empty_graph():
    g = Graph()
    # Ensure the internal state is clean
    g.vertices = dict()
    g.edges = []
    return g

@pytest.fixture
def acyclic_graph():
    g = Graph()
    # A -> B, C (isolated)
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    # Assuming add_edge populates the necessary internal structures
    g.add_edge("a", "b")
    return g

@pytest.fixture
def graph_with_self_loop():
    g = Graph()
    # A -> A (self loop)
    g.add_vertex("a")
    g.add_edge("a", "a")
    return g

@pytest.fixture
def cyclic_graph_simple():
    g = Graph()
    # A -> B -> C -> A (cycle)
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    g.add_edge("a", "b")
    g.add_edge("b", "c")
    g.add_edge("c", "a")
    return g

@pytest.fixture
def cyclic_disconnected_graph():
    g = Graph()
    # Component 1: A -> B -> A (cycle)
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_edge("a", "b")
    g.add_edge("b", "a")
    # Component 2: C (isolated)
    g.add_vertex("c")
    return g

class TestGraphHasCycle:

    def test_empty_graph_has_no_cycle(self, empty_graph):
        """Test case: An empty graph should not have a cycle."""
        assert empty_graph.has_cycle() is False

    def test_acyclic_graph_has_no_cycle(self, acyclic_graph):
        """Test case: A Directed Acyclic Graph (DAG) should not have a cycle."""
        assert acyclic_graph.has_cycle() is False

    def test_graph_with_self_loop_has_cycle(self, graph_with_self_loop):
        """Test case: A graph containing a self-loop must be reported as having a cycle."""
        assert graph_with_self_loop.has_cycle() is True

    def test_simple_cycle_detection(self, cyclic_graph_simple):
        """Test case: A simple cycle (A->B->C->A) should be detected."""
        assert cyclic_graph_simple.has_cycle() is True

    def test_disconnected_components_with_cycle(self, cyclic_disconnected_graph):
        """Test case: If any component has a cycle, the whole graph should be reported as cyclic."""
        assert cyclic_disconnected_graph.has_cycle() is True

    def test_cycle_after_edge_removal(self, cyclic_graph_simple):
        """
        Test case: If a cycle exists, removing one critical edge should potentially
        make the graph acyclic (if that edge was essential for the cycle).
        """
        # We assume the internal structure allows deletion
        # We remove the edge c -> a
        cyclic_graph_simple.delete_edge("c", "a")
        
        # The remaining graph is A -> B -> C (Acyclic)
        assert cyclic_graph_simple.has_cycle() is False
