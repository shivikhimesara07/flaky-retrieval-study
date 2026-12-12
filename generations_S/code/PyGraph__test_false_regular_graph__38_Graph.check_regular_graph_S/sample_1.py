import pytest
from py_graph_t.Graph import Graph
from py_graph_t.util.ValueBinding import ValueBinding
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex

@pytest.fixture
def empty_graph():
    """Fixture for a graph with no vertices and no edges."""
    g = Graph()
    g.vertices = {}
    g.edges = []
    return g

@pytest.fixture
def single_vertex_graph():
    """Fixture for a graph with one vertex and no edges."""
    g = Graph()
    g.vertices = {"A": True}
    g.edges = []
    return g

@pytest.fixture
def two_vertex_edge_graph():
    """Fixture for a graph with two vertices connected by one edge (K2)."""
    g = Graph()
    g.vertices = {"A": True, "B": True}
    # Edge (A, B)
    g.edges = [SimpleEdge(vertex_a="A", vertex_b="B", name="e1")]
    return g

@pytest.fixture
def three_vertex_path_graph():
    """Fixture for a path graph P3 (A-B-C). Degrees: A=1, B=2, C=1."""
    g = Graph()
    g.vertices = {"A": True, "B": True, "C": True}
    # A-B
    g.edges = [SimpleEdge(vertex_a="A", vertex_b="B", name="e1")]
    # B-C
    g.edges.append(SimpleEdge(vertex_a="B", vertex_b="C", name="e2"))
    return g

@pytest.fixture
def three_vertex_complete_graph():
    """Fixture for a complete graph K3 (triangle). Degrees: A=2, B=2, C=2."""
    g = Graph()
    g.vertices = {"A": True, "B": True, "C": True}
    # A-B
    g.edges = [SimpleEdge(vertex_a="A", vertex_b="B", name="e1")]
    # B-C
    g.edges.append(SimpleEdge(vertex_a="B", vertex_b="C", name="e2"))
    # C-A
    g.edges.append(SimpleEdge(vertex_a="C", vertex_b="A", name="e3"))
    return g

@pytest.fixture
def four_vertex_regular_graph():
    """Fixture for a C4 cycle graph (A-B-C-D-A). Degrees: 2, 2, 2, 2."""
    g = Graph()
    g.vertices = {"A": True, "B": True, "C": True, "D": True}
    # A-B
    g.edges = [SimpleEdge(vertex_a="A", vertex_b="B", name="e1")]
    # B-C
    g.edges.append(SimpleEdge(vertex_a="B", vertex_b="C", name="e2"))
    # C-D
    g.edges.append(SimpleEdge(vertex_a="C", vertex_b="D", name="e3"))
    # D-A
    g.edges.append(SimpleEdge(vertex_a="D", vertex_b="A", name="e4"))
    return g

@pytest.fixture
def four_vertex_non_regular_graph():
    """Fixture for a non-regular graph (Star graph). Degrees: 3, 1, 1, 1."""
    g = Graph()
    g.vertices = {"Center": True, "P1": True, "P2": True, "P3": True}
    # Center-P1
    g.edges = [SimpleEdge(vertex_a="Center", vertex_b="P1", name="e1")]
    # Center-P2
    g.edges.append(SimpleEdge(vertex_a="Center", vertex_b="P2", name="e2"))
    # Center-P3
    g.edges.append(SimpleEdge(vertex_a="Center", vertex_b="P3", name="e3"))
    return g


class TestGraphRegularity:

    # --- Positive Cases (Regular Graphs) ---

    def test_regular_graph_k2(self, two_vertex_edge_graph):
        """Test a simple regular graph (K2), where all degrees are 1."""
        # Degrees: A=1, B=1
        assert two_vertex_edge_graph.check_regular_graph() is True

    def test_regular_graph_k3(self, three_vertex_complete_graph):
        """Test a complete graph (K3), where all degrees are 2."""
        # Degrees: A=2, B=2, C=2
        assert three_vertex_complete_graph.check_regular_graph() is True

    def test_regular_graph_c4(self, four_vertex_regular_graph):
        """Test a cycle graph (C4), where all degrees are 2."""
        # Degrees: A=2, B=2, C=2, D=2
        assert four_vertex_regular_graph.check_regular_graph() is True

    def test_empty_graph_is_regular(self, empty_graph):
        """An empty graph (0 vertices) is vacuously regular."""
        # Valency list is empty, set size is 0. 0 <= 1 is True.
        assert empty_graph.check_regular_graph() is True

    # --- Negative Cases (Non-Regular Graphs) ---

    def test_non_regular_path_graph(self, three_vertex_path_graph):
        """Test a path graph P3 (A-B-C), degrees are 1, 2, 1."""
        # Degrees: A=1, B=2, C=1
        assert three_vertex_path_graph.check_regular_graph() is False

    def test_non_regular_star_graph(self, four_vertex_non_regular_graph):
        """Test a star graph, degrees are 3, 1, 1, 1."""
        # Degrees: Center=3, P1=1, P2=1, P3=1
        assert four_vertex_non_regular_graph.check_regular_graph() is False

    # --- Edge Cases and Complex Scenarios ---

    def test_single_vertex_graph_is_regular(self, single_vertex_graph):
        """A single isolated vertex is regular (degree 0)."""
        assert single_vertex_graph.check_regular_graph() is True

    def test_disjoint_regular_components(self, four_vertex_regular_graph):
        """
        Test a graph composed of two disjoint K2s (A-B, C-D). 
        This graph is 1-regular.
        
        We modify the fixture state to achieve this.
        """
        g = Graph()
        g.vertices = {"A": True, "B": True, "C": True, "D": True}
        # A-B
        g.edges = [SimpleEdge(vertex_a="A", vertex_b="B", name="e1")]
        # C-D
        g.edges.append(SimpleEdge(vertex_a="C", vertex_b="D", name="e2"))

        # Degrees: A=1, B=1, C=1, D=1
        assert g.check_regular_graph() is True

    def test_non_regular_with_self_loop(self):
        """
        Test a graph with a self-loop (A-A).
        A self-loop counts 1 towards the degree of A according to the implementation logic.
        
        Setup: A (loop), B (isolated).
        Degrees: A=1, B=0.
        """
        g = Graph()
        g.vertices = {"A": True, "B": True}
        # A-A (self loop)
        g.edges = [SimpleEdge(vertex_a="A", vertex_b="A", name="l1")]

        # Valency: [1, 0]. Not regular.
        assert g.check_regular_graph() is False
        
    def test_complex_mixed_regularity(self):
        """
        Test a graph where degrees are 2, 2, 2, but one vertex has degree 3.
        
        Setup: A-B, B-C, C-A (K3) + A-D (extra edge).
        Degrees: A=3, B=2, C=2, D=1.
        """
        g = Graph()
        g.vertices = {"A": True, "B": True, "C": True, "D": True}
        
        # K3 edges
        g.edges = [
            SimpleEdge(vertex_a="A", vertex_b="B", name="e1"),
            SimpleEdge(vertex_a="B", vertex_b="C", name="e2"),
            SimpleEdge(vertex_a="C", vertex_b="A", name="e3"),
        ]
        # Extra edge A-D
        g.edges.append(SimpleEdge(vertex_a="A", vertex_b="D", name="e4"))

        # Valency: A=3, B=2, C=2, D=1
        assert g.check_regular_graph() is False
