import pytest
from ..py_graph_t.Graph import Graph
from ..py_graph_t.util.ValueBinding import ValueBinding
from ..py_graph_t.edges.SimpleEdge import SimpleEdge
from ..py_graph_t.vertex.SimpleVertex import SimpleVertex
from ..py_graph_t.exceptions.SimpleGraphException import (
    VertexDuplicatedException,
    VertexNotExistsException,
    EdgeNotFoundException,
    EdgeNameExistsException
)

@pytest.fixture
def empty_graph():
    """A graph with 0 vertices and 0 edges."""
    g = Graph()
    return g

@pytest.fixture
def single_vertex_graph():
    """A graph with one vertex and no edges."""
    g = Graph()
    g.add_vertex("A")
    return g

@pytest.fixture
def path_graph_p3():
    """
    Path graph P3 (A-B-C).
    Valencies: A=1, B=2, C=1. Not regular.
    """
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_edge("A", "B", name="e1")
    g.add_edge("B", "C", name="e2")
    return g

@pytest.fixture
def cycle_graph_c3():
    """
    Cycle graph C3 (A-B-C-A).
    Valencies: A=2, B=2, C=2. Regular (degree 2).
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
def complete_graph_k4():
    """
    Complete graph K4. All 4 vertices have degree 3. Regular.
    """
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_vertex("D")
    # Edges: AB, AC, AD, BC, BD, CD
    g.add_edge("A", "B", name="e1")
    g.add_edge("A", "C", name="e2")
    g.add_edge("A", "D", name="e3")
    g.add_edge("B", "C", name="e4")
    g.add_edge("B", "D", name="e5")
    g.add_edge("C", "D", name="e6")
    return g

@pytest.fixture
def graph_with_self_loops_and_multiedges():
    """
    A graph designed to test high valency calculation:
    A -- B
    | \/
    A has a self-loop.
    A: 1 (to B) + 2 (self-loop) = 3
    B: 1 (to A) = 1
    """
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    # Simple edge
    g.add_edge("A", "B", name="e1")
    # Self loop on A (counts 2)
    g.add_edge("A", "A", name="e2")
    return g


class TestGraphRegularity:

    def test_empty_graph_is_regular(self, empty_graph):
        """T0: An empty graph (0 vertices) is trivially regular."""
        assert empty_graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self, single_vertex_graph):
        """T1: A graph with one vertex and zero edges is regular (degree 0)."""
        assert single_vertex_graph.check_regular_graph() is True

    def test_regular_graph_is_detected(self, cycle_graph_c3):
        """T2: A graph where all vertices have the same degree (C3, degree 2) is regular."""
        assert cycle_graph_c3.check_regular_graph() is True

    def test_complete_graph_is_regular(self, complete_graph_k4):
        """T3: A complete graph (K4, degree 3) is regular."""
        assert complete_graph_k4.check_regular_graph() is True

    def test_non_regular_path_graph_is_detected(self, path_graph_p3):
        """T4: A path graph (P3) where degrees are {1, 2, 1} is non-regular."""
        assert path_graph_p3.check_regular_graph() is False

    def test_non_regular_star_graph_is_detected(self):
        """T5: Test a Star graph (A center, B, C leaves). Degrees: 2, 1, 1. Not regular."""
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_vertex("C")
        g.add_edge("A", "B", name="e1")
        g.add_edge("A", "C", name="e2")
        
        # Degrees: A=2, B=1, C=1.
        assert g.check_regular_graph() is False

    def test_graph_with_self_loops_and_multiedges_is_non_regular(self, graph_with_self_loops_and_multiedges):
        """T6: Test degree calculation with self-loops and multiedges.
        A's degree is 3 (1+2). B's degree is 1. They are not equal.
        """
        assert graph_with_self_loops_and_multiedges.check_regular_graph() is False

    def test_graph_with_only_self_loops_is_regular(self):
        """T7: A graph consisting only of self-loops (A-A, B-B). If all vertices have the same number of self-loops, it is regular."""
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        g.add_edge("A", "A", name="s1")
        g.add_edge("B", "B", name="s2")
        # Degrees: A=2, B=2. Regular.
        assert g.check_regular_graph() is True
