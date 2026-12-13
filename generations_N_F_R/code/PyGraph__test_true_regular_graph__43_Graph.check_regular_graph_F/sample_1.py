import pytest
from py_graph_t.Graph import Graph
# --- Mocks for internal classes used by the SUT ---
# Since SimpleVertex and the Edge structure are internal components not provided,
# we define minimal mocks here to ensure the tests can run and focus on the Graph logic.

class SimpleVertex:
    """Mock SimpleVertex used by the Graph implementation."""
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.name == other.name
        # Allow comparison against the vertex name used in the iteration loop
        return self.name == other

class MockEdge:
    """Mock Edge used by the Graph implementation."""
    def __init__(self, v1_name, v2_name):
        # We assume that the Graph implementation converts names to SimpleVertex objects
        # when checking edges, so we simulate that by storing the name and relying on
        # the comparison logic in the SUT to handle the object equality check.
        self.vertex_a = v1_name
        self.vertex_b = v2_name

# We must patch or adjust the Graph setup to use these mocks if we were running this
# in a real isolated environment. For this test file, we assume the Graph instance
# we are testing is capable of using objects that behave like these mocks.
# We will manually construct the state (vertices and edges) required for the test.

@pytest.fixture
def graph():
    """Fixture to provide a clean Graph instance."""
    return Graph()

def setup_graph(g: Graph, vertices_data, edges_data):
    """Helper function to manually set up the internal state of the Graph."""
    # Manually set vertices
    g.vertices = {v: SimpleVertex(v) for v in vertices_data}
    # Manually set edges (using MockEdge to satisfy the structure checks)
    g.edges = [MockEdge(u, v) for u, v in edges_data]

def test_regular_graph_k4_is_3_regular(graph: Graph):
    """
    Test case: A complete graph K4 (4 vertices, 6 edges).
    All vertices have degree 3. Should be True.
    """
    vertices = ["A", "B", "C", "D"]
    # All pairs in K4
    edges = [
        ("A", "B"), ("A", "C"), ("A", "D"),
        ("B", "C"), ("B", "D"),
        ("C", "D")
    ]

    setup_graph(graph, vertices, edges)
    
    # Expected degree: 3 for all vertices
    assert graph.check_regular_graph() is True

def test_regular_graph_empty_is_regular(graph: Graph):
    """
    Test case: An empty graph (0 vertices).
    Should be considered trivially regular.
    """
    # Graph is initialized empty by the fixture
    assert graph.check_regular_graph() is True

def test_regular_graph_single_vertex_is_regular(graph: Graph):
    """
    Test case: A graph with one isolated vertex.
    Should be 0-regular.
    """
    vertices = ["A"]
    edges = []
    setup_graph(graph, vertices, edges)
    assert graph.check_regular_graph() is True

def test_non_regular_graph_path_graph(graph: Graph):
    """
    Test case: A path graph (A-B-C).
    Degrees are 1, 2, 1. Not regular. Should be False.
    """
    vertices = ["A", "B", "C"]
    edges = [
        ("A", "B"),
        ("B", "C")
    ]
    setup_graph(graph, vertices, edges)
    assert graph.check_regular_graph() is False

def test_non_regular_graph_star_graph(graph: Graph):
    """
    Test case: A star graph (one central node connected to others).
    Degrees: Center=3, Leaves=1, 1, 1. Not regular. Should be False.
    """
    vertices = ["Center", "L1", "L2", "L3"]
    edges = [
        ("Center", "L1"),
        ("Center", "L2"),
        ("Center", "L3")
    ]
    setup_graph(graph, vertices, edges)
    assert graph.check_regular_graph() is False

def test_regular_graph_two_nodes_one_edge(graph: Graph):
    """
    Test case: Two nodes connected by one edge (1-regular).
    Should be True.
    """
    vertices = ["A", "B"]
    edges = [("A", "B")]
    setup_graph(graph, vertices, edges)
    assert graph.check_regular_graph() is True
