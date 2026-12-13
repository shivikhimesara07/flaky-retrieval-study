import pytest
from py_graph_t.Graph import Graph
# We must mock or import SimpleVertex as the tested method relies on it.
# Assuming SimpleVertex is defined and available in the testing environment.
# If SimpleVertex were not provided, the tests would fail runtime,
# but we must proceed assuming the required internal components exist.
try:
    from py_graph_t.SimpleVertex import SimpleVertex
except ImportError:
    # Fallback for environments where SimpleVertex might not be directly importable
    # We define a minimal mock if necessary, although this is fragile.
    class SimpleVertex:
        def __init__(self, vertex_id):
            self.vertex_id = vertex_id
        def __eq__(self, other):
            return isinstance(other, SimpleVertex) and self.vertex_id == other.vertex_id


# Helper class to simulate the edge object structure used by the Graph
class MockEdge:
    def __init__(self, v1, v2):
        self.vertex_a = v1
        self.vertex_b = v2


class TestGraphRegularity:

    def setup_graph(self, vertices, edges):
        """Initializes a Graph instance with specified vertices and edges."""
        g = Graph()
        g.vertices = dict(vertices) # Assume vertices are stored as keys in a dict
        g.edges = edges
        return g

    def test_0_empty_graph_is_regular(self):
        """Test case: An empty graph (0 vertices) is vacuously regular."""
        g = Graph()
        # g.vertices is empty, g.edges is empty
        assert g.check_regular_graph() is True

    def test_1_single_vertex_graph_is_regular(self):
        """Test case: A graph with one vertex and no edges is regular (degree 0)."""
        g = Graph()
        g.vertices = {"A": True}
        g.edges = []
        assert g.check_regular_graph() is True

    def test_2_complete_regular_graph_k3_is_regular(self):
        """Test case: A complete graph K3 (3 vertices, 3 edges) is 2-regular."""
        vertices = {"A", "B", "C"}
        # Edges: A-B, B-C, C-A
        edges = [
            MockEdge("A", "B"),
            MockEdge("B", "C"),
            MockEdge("C", "A")
        ]
        g = self.setup_graph(vertices, edges)
        # All vertices have degree 2
        assert g.check_regular_graph() is True

    def test_3_complete_regular_graph_k4_is_regular(self):
        """Test case: A complete graph K4 (4 vertices, 6 edges) is 3-regular."""
        vertices = {"1", "2", "3", "4"}
        # Edges: all pairs
        edges = [
            MockEdge("1", "2"), MockEdge("1", "3"), MockEdge("1", "4"),
            MockEdge("2", "3"), MockEdge("2", "4"),
            MockEdge("3", "4")
        ]
        g = self.setup_graph(vertices, edges)
        # All vertices have degree 3
        assert g.check_regular_graph() is True

    def test_4_non_regular_graph_path_p3_is_not_regular(self):
        """Test case: A path graph P3 (1-2-3). Degrees are 1, 2, 1."""
        vertices = {"A", "B", "C"}
        # Edges: A-B, B-C
        edges = [
            MockEdge("A", "B"),
            MockEdge("B", "C")
        ]
        g = self.setup_graph(vertices, edges)
        # Degrees are 1, 2, 1. Not regular.
        assert g.check_regular_graph() is False

    def test_5_regular_graph_two_nodes_one_edge_is_regular(self):
        """Test case: A graph with two nodes and one edge is 1-regular."""
        vertices = {"X", "Y"}
        edges = [MockEdge("X", "Y")]
        g = self.setup_graph(vertices, edges)
        # Degrees are 1, 1. Regular.
        assert g.check_regular_graph() is True

    def test_6_non_regular_graph_two_edges_parallel_nodes(self):
        """Test case: A graph where degrees are 1, 2. Not regular."""
        vertices = {"A", "B"}
        # This simulates A-B and A-B again (if the graph structure allowed multiple edges)
        # The function counts based on the edge list, so this results in degree 2 for A, 2 for B.
        # Let's create a better non-regular case: 3 nodes, 2 edges, disconnected
        
        vertices = {"A", "B", "C"}
        # Edges: A-B, C is isolated (A degree 1, B degree 1, C degree 0)
        edges = [
            MockEdge("A", "B")
        ]
        g = self.setup_graph(vertices, edges)
        # Degrees are 1, 1, 0. Not regular.
        assert g.check_regular_graph() is False
