import pytest
from py_graph_t.Graph import Graph
from py_graph_t.vertex.SimpleVertex import SimpleVertex
# We assume SimpleEdge and other necessary components exist for graph construction

@pytest.fixture
def empty_graph():
    g = Graph()
    # Ensure the state is clean for the test
    g.vertices = {}
    g.edges = []
    return g

@pytest.fixture
def single_vertex_graph():
    g = Graph()
    g.vertices = {"a": SimpleVertex("a")}
    g.edges = []
    return g

@pytest.fixture
def k3_regular_graph():
    # A complete graph K3 (triangle) is 2-regular
    g = Graph()
    g.vertices = {
        "a": SimpleVertex("a"),
        "b": SimpleVertex("b"),
        "c": SimpleVertex("c"),
    }
    # Edges: (a, b), (b, c), (c, a). All have degree 2.
    g.edges = [
        # Assuming SimpleEdge is constructed properly
        type('SimpleEdge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
        type('SimpleEdge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(),
        type('SimpleEdge', (object,), {'vertex_a': 'c', 'vertex_b': 'a'})(),
    ]
    return g

@pytest.fixture
def path_graph_p4_non_regular():
    # A path P4 (a-b-c-d) is non-regular (degrees 1, 2, 2, 1)
    g = Graph()
    g.vertices = {
        "a": SimpleVertex("a"),
        "b": SimpleVertex("b"),
        "c": SimpleVertex("c"),
        "d": SimpleVertex("d"),
    }
    g.edges = [
        type('SimpleEdge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
        type('SimpleEdge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(),
        type('SimpleEdge', (object,), {'vertex_a': 'c', 'vertex_b': 'd'})(),
    ]
    return g

@pytest.fixture
def regular_with_loop():
    # A graph with a self-loop (a, a). Degree count: a=3, b=2. This is non-regular.
    # To make it regular, let's test a regular graph that includes a loop
    # Example: A single vertex with a loop (1-regular if counting a loop twice, or 2-regular if counting once)
    g = Graph()
    g.vertices = {"a": SimpleVertex("a")}
    # A self-loop is counted twice in degree calculation (a connects to itself twice)
    g.edges = [
        type('SimpleEdge', (object,), {'vertex_a': 'a', 'vertex_b': 'a'})(),
    ]
    # Degree of 'a' is 2. Since there is only one vertex, it is regular.
    return g


class TestGraphRegularity:
    """Tests for Graph.check_regular_graph method."""

    def test_empty_graph_is_regular(self, empty_graph):
        # 0 vertices, 0 edges. The set of valencies is empty, len(set) = 0.
        assert empty_graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self, single_vertex_graph):
        # 1 vertex, 0 edges. Valency = [0].
        assert single_vertex_graph.check_regular_graph() is True

    def test_regular_graph_k3_is_regular(self, k3_regular_graph):
        # K3 is 2-regular.
        assert k3_regular_graph.check_regular_graph() is True

    def test_path_graph_p4_is_not_regular(self, path_graph_p4_non_regular):
        # Degrees are (1, 2, 2, 1). Not all equal.
        assert path_graph_p4_non_regular.check_regular_graph() is False

    def test_regular_graph_single_vertex_with_loop_is_regular(self, regular_with_loop):
        # Graph A with self-loop (A->A). Degree of A is 2. Only one vertex, so it is regular.
        assert regular_with_loop.check_regular_graph() is True

    def test_non_regular_graph_unequal_degrees(self):
        # Create a graph: a (degree 3), b (degree 1)
        g = Graph()
        g.vertices = {"a": SimpleVertex("a"), "b": SimpleVertex("b")}
        
        # Edges: (a, b), (a, a), (a, a) -- assuming SimpleEdge structure
        # If we assume standard graph definition where self-loop adds 2 to degree:
        # a: 1 (to b) + 2 (loops) = 3
        # b: 1 (to a) = 1
        g.edges = [
            type('SimpleEdge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
            type('SimpleEdge', (object,), {'vertex_a': 'a', 'vertex_b': 'a'})(),
            type('SimpleEdge', (object,), {'vertex_a': 'a', 'vertex_b': 'a'})(),
        ]
        
        assert g.check_regular_graph() is False

    def test_regular_graph_disconnected_components_is_regular(self):
        # Two disconnected K2 graphs (a-b and c-d). All degrees are 1.
        g = Graph()
        g.vertices = {
            "a": SimpleVertex("a"),
            "b": SimpleVertex("b"),
            "c": SimpleVertex("c"),
            "d": SimpleVertex("d"),
        }
        g.edges = [
            # Component 1
            type('SimpleEdge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
            # Component 2
            type('SimpleEdge', (object,), {'vertex_a': 'c', 'vertex_b': 'd'})(),
        ]
        
        # All degrees are 1.
        assert g.check_regular_graph() is True
