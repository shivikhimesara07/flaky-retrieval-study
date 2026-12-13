import pytest
from py_graph_t.Graph import Graph
from py_graph_t.util.ValueBinding import ValueBinding
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex
# Assuming necessary exceptions are available, though not strictly needed for this function test
from py_graph_t.exceptions.SimpleGraphException import (
    VertexDuplicatedException,
    VertexNotExistsException,
    EdgeNotFoundException,
    EdgeNameExistsException
)


@pytest.fixture
def empty_graph():
    """A graph with no vertices and no edges."""
    g = Graph()
    return g

@pytest.fixture
def single_vertex_graph():
    """A graph with one vertex 'a' and no edges."""
    g = Graph()
    # We must assume the existence of add_vertex() as seen in the provided examples
    g.add_vertex("a")
    return g

@pytest.fixture
def c3_graph():
    """A cycle graph C3 (Triangle: a-b, b-c, c-a). All degrees should be 2."""
    g = Graph()
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    g.add_edge("a", "b", name="ab")
    g.add_edge("b", "c", name="bc")
    g.add_edge("c", "a", name="ca")
    return g

@pytest.fixture
def path_graph_p4():
    """A path graph P4 (a-b-c-d). Degrees: 1, 2, 2, 1. Not regular."""
    g = Graph()
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    g.add_vertex("d")
    g.add_edge("a", "b", name="ab")
    g.add_edge("b", "c", name="bc")
    g.add_edge("c", "d", name="cd")
    return g

@pytest.fixture
def star_graph():
    """A star graph (a is center, b, c, d are leaves). Degrees: 3, 1, 1, 1. Not regular."""
    g = Graph()
    g.add_vertex("a")
    g.add_vertex("b")
    g.add_vertex("c")
    g.add_vertex("d")
    g.add_edge("a", "b", name="ab")
    g.add_edge("a", "c", name="ac")
    g.add_edge("a", "d", name="ad")
    return g

@pytest.fixture
def regular_self_loop_graph():
    """A graph with one vertex 'a' and one self-loop (a-a). Degree should be 1."""
    g = Graph()
    g.add_vertex("a")
    g.add_edge("a", "a", name="loop")
    return g

class TestGraphRegularity:
    
    def test_empty_graph_is_regular(self, empty_graph):
        """Test case: An empty graph (0 vertices) is considered regular."""
        assert empty_graph.check_regular_graph() is True

    def test_single_vertex_no_edges_is_regular(self, single_vertex_graph):
        """Test case: A single isolated vertex is regular (degree 0)."""
        assert single_vertex_graph.check_regular_graph() is True

    def test_c3_graph_is_regular(self, c3_graph):
        """Test case: A cycle graph C3 (all degrees 2) is regular."""
        assert c3_graph.check_regular_graph() is True

    def test_regular_self_loop_graph_is_regular(self, regular_self_loop_graph):
        """Test case: A single vertex with a self-loop (degree 1) is regular."""
        # The implementation counts the self-loop contribution as 1.
        assert regular_self_loop_graph.check_regular_graph() is True

    def test_path_graph_is_not_regular(self, path_graph_p4):
        """Test case: A path graph P4 (degrees 1, 2, 2, 1) is not regular."""
        assert path_graph_p4.check_regular_graph() is False

    def test_star_graph_is_not_regular(self, star_graph):
        """Test case: A star graph (degrees 3, 1, 1, 1) is not regular."""
        assert star_graph.check_regular_graph() is False

    def test_non_regular_mixed_degrees(self):
        """Test case: A custom graph with varying degrees (e.g., degrees 1, 2, 3)."""
        g = Graph()
        g.add_vertex("a")
        g.add_vertex("b")
        g.add_vertex("c")
        # Edges: (a, b), (b, c), (a, c)
        g.add_edge("a", "b", name="ab") # a: 1, b: 1
        g.add_edge("b", "c", name="bc") # b: 2, c: 1
        g.add_edge("a", "c", name="ac") # a: 2, c: 2
        # Degrees are [2, 2, 2] -> This is C3, which is regular. Let's modify it.
        
        # Make it non-regular: (a, b), (b, c), (a, a)
        g_non_regular = Graph()
        g_non_regular.add_vertex("a")
        g_non_regular.add_vertex("b")
        g_non_regular.add_vertex("c")
        g_non_regular.add_edge("a", "b", name="ab") # a: 1, b: 1
        g_non_regular.add_edge("b", "c", name="bc") # b: 2, c: 1
        g_non_regular.add_edge("a", "a", name="aa") # a: 2, b: 2, c: 1. Degrees [2, 2, 1].
        
        assert g_non_regular.check_regular_graph() is False

    def test_regular_complete_graph_k4(self):
        """Test case: A complete graph K4 (all degrees 3) is regular."""
        g = Graph()
        g.add_vertex("a")
        g.add_vertex("b")
        g.add_vertex("c")
        g.add_vertex("d")
        
        # Edges: ab, ac, ad, bc, bd, cd (6 edges)
        g.add_edge("a", "b", name="ab")
        g.add_edge("a", "c", name="ac")
        g.add_edge("a", "d", name="ad")
        g.add_edge("b", "c", name="bc")
        g.add_edge("b", "d", name="bd")
        g.add_edge("c", "d", name="cd")
        
        # All vertices have degree 3.
        assert g.check_regular_graph() is True
