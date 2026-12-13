import pytest
from py_graph_t.Graph import Graph
from py_graph_t.vertex.SimpleVertex import SimpleVertex
# Note: We assume the Graph class has methods like add_vertex and add_edge
# that correctly populate self.vertices and self.edges.

@pytest.fixture
def empty_graph():
    g = Graph()
    return g

@pytest.fixture
def single_vertex_graph():
    g = Graph()
    g.vertices = {"a": True} # Manually setting vertices for simplicity
    return g

@pytest.fixture
def complete_graph_k3():
    # A complete graph K3 (triangle) where every vertex has degree 2
    g = Graph()
    g.vertices = {"a": True, "b": True, "c": True}
    # Edges: (a,b), (b,c), (c,a)
    g.edges = [
        # Edges are SimpleEdge objects. We simulate their creation here.
        # Assuming SimpleEdge is defined and has vertex_a/vertex_b attributes
        type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
        type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(),
        type('Edge', (object,), {'vertex_a': 'c', 'vertex_b': 'a'})(),
    ]
    return g

@pytest.fixture
def non_regular_graph_path_p4():
    # A path graph P4: a -- b -- c -- d
    # Degrees: a=1, b=2, c=2, d=1. Not regular.
    g = Graph()
    g.vertices = {"a": True, "b": True, "c": True, "d": True}
    g.edges = [
        type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
        type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'})(),
        type('Edge', (object,), {'vertex_a': 'c', 'vertex_b': 'd'})(),
    ]
    return g

@pytest.fixture
def regular_graph_with_loops_k2_multi():
    # Two vertices connected by multiple edges and a self-loop
    # a -> a (degree +2)
    # a -> b (degree +1)
    # b -> a (degree +1)
    # Total degrees: a=4, b=2. This is NOT regular.
    # Let's create a regular graph: K2 (a-b, 2 edges)
    g = Graph()
    g.vertices = {"a": True, "b": True}
    g.edges = [
        type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
        type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
    ]
    # Degrees: a=2, b=2. This is regular (2-regular).
    return g


class TestGraphCheckRegularGraph:

    def test_empty_graph_is_regular(self, empty_graph):
        # An empty graph (0 vertices) is considered trivially regular.
        assert empty_graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self, single_vertex_graph):
        # A graph with one vertex and no edges is 0-regular.
        assert single_vertex_graph.check_regular_graph() is True

    def test_regular_graph_is_true(self, complete_graph_k3):
        # K3 is 2-regular. All degrees should be 2.
        assert complete_graph_k3.check_regular_graph() is True

    def test_regular_graph_with_multiple_edges_is_true(self, regular_graph_with_loops_k2_multi):
        # A graph where all degrees are 2, regardless of multiplicity.
        assert regular_graph_with_loops_k2_multi.check_regular_graph() is True

    def test_non_regular_graph_is_false(self, non_regular_graph_path_p4):
        # P4 (1, 2, 2, 1) is not regular.
        assert non_regular_graph_path_p4.check_regular_graph() is False

    def test_graph_with_isolated_vertices_is_false(self):
        # Graph: a -- b, c (isolated). Degrees: a=1, b=1, c=0. Not regular.
        g = Graph()
        g.vertices = {"a": True, "b": True, "c": True}
        g.edges = [
            type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'})(),
        ]
        assert g.check_regular_graph() is False

    def test_regular_graph_all_zero_degree(self):
        # Graph with multiple vertices but no edges. (0-regular)
        g = Graph()
        g.vertices = {"a": True, "b": True, "c": True}
        g.edges = []
        assert g.check_regular_graph() is True
