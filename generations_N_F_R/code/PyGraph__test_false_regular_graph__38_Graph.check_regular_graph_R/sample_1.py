import pytest
from py_graph_t.Graph import Graph
from py_graph_t.vertex.SimpleVertex import SimpleVertex
from py_graph_t.edges.SimpleEdge import SimpleEdge

# Helper function to create a simple setup for testing
def setup_graph(vertices_data, edges_data):
    g = Graph()
    # Manually setting up the state required by the SUT
    g.vertices = vertices_data
    g.edges = edges_data
    return g

class TestGraphCheckRegularGraph:
    """
    Unit tests for Graph.check_regular_graph()
    """

    def test_regular_graph_complete_graph_k3(self):
        # Setup: Triangle (3 vertices, 3 edges). All degrees should be 2.
        v_a = SimpleVertex("a")
        v_b = SimpleVertex("b")
        v_c = SimpleVertex("c")
        
        # Vertices are just identifiers in the dict keys, but we need the objects for the degree check
        vertices = {"a": v_a, "b": v_b, "c": v_c}
        
        # Edges: a-b, b-c, c-a
        e1 = SimpleEdge(v_a, v_b)
        e2 = SimpleEdge(v_b, v_c)
        e3 = SimpleEdge(v_c, v_a)
        edges = [e1, e2, e3]

        g = setup_graph(vertices, edges)
        
        # Expected degrees: [2, 2, 2]
        assert g.check_regular_graph() is True

    def test_regular_graph_single_vertex_no_edges(self):
        # Setup: Single vertex (Degree 0). This is a regular graph (degree 0).
        v_a = SimpleVertex("a")
        vertices = {"a": v_a}
        edges = []
        
        g = setup_graph(vertices, edges)
        
        # Expected degrees: [0]
        assert g.check_regular_graph() is True

    def test_regular_graph_disconnected_components(self):
        # Setup: Two isolated K2 components (a-b, c-d). All degrees are 1.
        v_a = SimpleVertex("a")
        v_b = SimpleVertex("b")
        v_c = SimpleVertex("c")
        v_d = SimpleVertex("d")
        
        vertices = {"a": v_a, "b": v_b, "c": v_c, "d": v_d}
        
        # Edges: a-b and c-d
        e1 = SimpleEdge(v_a, v_b)
        e2 = SimpleEdge(v_c, v_d)
        edges = [e1, e2]
        
        g = setup_graph(vertices, edges)
        
        # Expected degrees: [1, 1, 1, 1]
        assert g.check_regular_graph() is True

    def test_non_regular_graph_path_graph_p3(self):
        # Setup: Path graph a-b-c. Degrees: [1, 2, 1]
        v_a = SimpleVertex("a")
        v_b = SimpleVertex("b")
        v_c = SimpleVertex("c")

        vertices = {"a": v_a, "b": v_b, "c": v_c}
        
        # Edges: a-b and b-c
        e1 = SimpleEdge(v_a, v_b)
        e2 = SimpleEdge(v_b, v_c)
        edges = [e1, e2]

        g = setup_graph(vertices, edges)
        
        # Expected degrees: [1, 2, 1]
        assert g.check_regular_graph() is False

    def test_non_regular_graph_star_graph(self):
        # Setup: Star graph (a connected to b, c, d). Degrees: [3, 1, 1, 1]
        v_a = SimpleVertex("a")
        v_b = SimpleVertex("b")
        v_c = SimpleVertex("c")
        v_d = SimpleVertex("d")

        vertices = {"a": v_a, "b": v_b, "c": v_c, "d": v_d}
        
        # Edges: a-b, a-c, a-d
        e1 = SimpleEdge(v_a, v_b)
        e2 = SimpleEdge(v_a, v_c)
        e3 = SimpleEdge(v_a, v_d)
        edges = [e1, e2, e3]

        g = setup_graph(vertices, edges)
        
        # Expected degrees: [3, 1, 1, 1]
        assert g.check_regular_graph() is False

    def test_empty_graph(self):
        # Setup: 0 vertices, 0 edges.
        g = setup_graph({}, [])
        
        # If there are no vertices, valency is [], len(set([])) = 0. 0 <= 1 is True.
        assert g.check_regular_graph() is True

    def test_graph_with_self_loop(self):
        # Setup: Single vertex 'a' with a self loop (a-a). Degree = 2.
        v_a = SimpleVertex("a")
        vertices = {"a": v_a}
        
        # The degree calculation counts both endpoints, so a self-loop contributes 2.
        e1 = SimpleEdge(v_a, v_a)
        edges = [e1]
        
        g = setup_graph(vertices, edges)
        
        # Expected degrees: [2]
        assert g.check_regular_graph() is True
