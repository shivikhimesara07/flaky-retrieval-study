import pytest
from py_graph_t.Graph import Graph
# We need to import SimpleVertex because it is used within the Graph class implementation
# For testing purposes, we assume it is available in the path or we mock it minimally if necessary.
# Since the provided code snippet shows it is used directly, we assume it is accessible.
# If SimpleVertex was a dependency that we needed to fully mock, we would use unittest.mock.
# For simplicity and adherence to the prompt, we assume a minimal mock/structure is sufficient.
class SimpleVertex:
    """Minimal stand-in for SimpleVertex used by Graph.check_regular_graph"""
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id

    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.vertex_id == other.vertex_id
        # The graph seems to compare the SimpleVertex object (aux) against the attributes (j.vertex_a/b)
        # We assume the attributes in the edges are comparable to SimpleVertex instances.
        return False


# Helper class to simulate an edge object as used by the Graph implementation
class MockEdge:
    def __init__(self, v_a, v_b):
        self.vertex_a = v_a
        self.vertex_b = v_b


class TestGraphCheckRegularGraph:
    @pytest.fixture
    def setup_empty_graph(self):
        g = Graph()
        return g

    def test_empty_graph_is_regular(self, setup_empty_graph):
        """An empty graph (no vertices, no edges) should technically be regular (all degrees are 0)."""
        graph = setup_empty_graph
        # In the provided implementation, if self.vertices is empty, valency=[] and len(set([])) is 0. 0 <= 1 is True.
        assert graph.check_regular_graph() is True

    def test_single_vertex_no_edges_is_regular(self):
        """A graph with one vertex and no edges is regular (degree 0)."""
        graph = Graph()
        graph.vertices = {"A"}
        assert graph.check_regular_graph() is True

    def test_regular_graph_cycle_of_3(self):
        """C3 (Triangle) is a 2-regular graph."""
        graph = Graph()
        graph.vertices = {"A", "B", "C"}
        # A-B, B-C, C-A (all degree 2)
        graph.edges = [
            MockEdge("A", "B"),
            MockEdge("B", "C"),
            MockEdge("C", "A"),
        ]
        # Expected valency: [2, 2, 2]
        assert graph.check_regular_graph() is True

    def test_regular_graph_cycle_of_4(self):
        """C4 (Square) is a 2-regular graph."""
        graph = Graph()
        graph.vertices = {"A", "B", "C", "D"}
        # A-B, B-C, C-D, D-A (all degree 2)
        graph.edges = [
            MockEdge("A", "B"),
            MockEdge("B", "C"),
            MockEdge("C", "D"),
            MockEdge("D", "A"),
        ]
        # Expected valency: [2, 2, 2, 2]
        assert graph.check_regular_graph() is True

    def test_regular_graph_complete_graph_k4(self):
        """K4 (Complete graph on 4 vertices) is a 3-regular graph."""
        graph = Graph()
        graph.vertices = {"A", "B", "C", "D"}
        # 6 edges needed (4 choose 2)
        graph.edges = [
            MockEdge("A", "B"),
            MockEdge("A", "C"),
            MockEdge("A", "D"),
            MockEdge("B", "C"),
            MockEdge("B", "D"),
            MockEdge("C", "D"),
        ]
        # Expected valency: [3, 3, 3, 3]
        assert graph.check_regular_graph() is True

    def test_non_regular_graph_path_graph(self):
        """A path graph (P4) is 1-regular at ends and 2-regular in middle."""
        graph = Graph()
        graph.vertices = {"A", "B", "C", "D"}
        # A-B, B-C, C-D
        graph.edges = [
            MockEdge("A", "B"),
            MockEdge("B", "C"),
            MockEdge("C", "D"),
        ]
        # Expected valency: [1, 2, 2, 1]
        assert graph.check_regular_graph() is False

    def test_non_regular_graph_star_graph(self):
        """A star graph is highly non-regular."""
        graph = Graph()
        graph.vertices = {"Center", "Leaf1", "Leaf2", "Leaf3"}
        # Center connected to all leaves
        graph.edges = [
            MockEdge("Center", "Leaf1"),
            MockEdge("Center", "Leaf2"),
            MockEdge("Center", "Leaf3"),
        ]
        # Expected valency: [3, 1, 1, 1]
        assert graph.check_regular_graph() is False

    def test_non_regular_graph_uneven_degrees(self):
        """A simple graph where degrees are [1, 2, 3]"""
        graph = Graph()
        graph.vertices = {"A", "B", "C"}
        # A-B (degree 1 for A, 1 for B)
        # B-C (degree 2 for B, 1 for C)
        # If we assume the edges are (A,B), (B,C)
        graph.edges = [
            MockEdge("A", "B"),
            MockEdge("B", "C"),
        ]
        # Expected valency: [1, 2, 1]
        assert graph.check_regular_graph() is False

    def test_graph_with_isolated_vertices_and_edges(self):
        """Test case where some vertices are isolated (degree 0) and others are connected."""
        graph = Graph()
        # V1, V2 are connected (degree 1). V3 is isolated (degree 0).
        graph.vertices = {"V1", "V2", "V3"}
        graph.edges = [
            MockEdge("V1", "V2"),
        ]
        # Expected valency: [1, 1, 0]
        assert graph.check_regular_graph() is False
