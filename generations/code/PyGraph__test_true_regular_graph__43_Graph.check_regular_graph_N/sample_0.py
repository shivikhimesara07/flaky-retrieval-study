import pytest
from py_graph_t.Graph import Graph

# --- Mock dependencies ---
# Since Graph relies on SimpleVertex to represent edges, we must define a minimal mock.
# Assuming SimpleVertex structure is (vertex_a, vertex_b)
class SimpleVertex:
    def __init__(self, v_a, v_b):
        self.vertex_a = v_a
        self.vertex_b = v_b
    
    # Required for the comparison logic in the target method
    def __eq__(self, other):
        # This mock doesn't need a full complex comparison, just enough to run the test
        return False 

# --- Fixtures ---

@pytest.fixture
def empty_graph():
    """Fixture for a graph with no vertices and no edges."""
    g = Graph()
    # self.vertices is initialized as a dict()
    return g

@pytest.fixture
def single_vertex_graph():
    """Fixture for a graph with one vertex and zero edges."""
    g = Graph()
    g.vertices = {1}
    return g

@pytest.fixture
def k2_graph():
    """Fixture for a graph with 2 vertices and 1 edge (a regular graph of degree 1)."""
    g = Graph()
    g.vertices = {1, 2}
    g.edges = [SimpleVertex(1, 2)]
    return g

@pytest.fixture
def c4_graph():
    """Fixture for a Cycle Graph C4 (a regular graph of degree 2)."""
    g = Graph()
    g.vertices = {1, 2, 3, 4}
    g.edges = [
        SimpleVertex(1, 2),
        SimpleVertex(2, 3),
        SimpleVertex(3, 4),
        SimpleVertex(4, 1),
    ]
    return g

@pytest.fixture
def path_graph_p3():
    """Fixture for a Path Graph P3 (1-2-3), which is NOT regular."""
    g = Graph()
    g.vertices = {1, 2, 3}
    g.edges = [
        SimpleVertex(1, 2),
        SimpleVertex(2, 3),
    ]
    return g

@pytest.fixture
def k4_graph():
    """Fixture for a Complete Graph K4 (a regular graph of degree 3)."""
    g = Graph()
    g.vertices = {1, 2, 3, 4}
    g.edges = [
        SimpleVertex(1, 2),
        SimpleVertex(1, 3),
        SimpleVertex(1, 4),
        SimpleVertex(2, 3),
        SimpleVertex(2, 4),
        SimpleVertex(3, 4),
    ]
    return g

# --- Tests ---

def test_empty_graph_is_regular(empty_graph):
    """Test case: An empty graph (0 vertices) is considered regular (vacuously true)."""
    # The implementation relies on iterating over vertices. If vertices is empty, valency=[]
    # len(set([])) is 0. 0 <= 1 is True.
    assert empty_graph.check_regular_graph() is True

def test_single_vertex_graph_is_regular(single_vertex_graph):
    """Test case: A graph with one vertex (degree 0) is regular."""
    assert single_vertex_graph.check_regular_graph() is True

def test_k2_graph_is_regular(k2_graph):
    """Test case: K2 (two vertices, one edge) is regular (degree 1)."""
    assert k2_graph.check_regular_graph() is True

def test_c4_graph_is_regular(c4_graph):
    """Test case: C4 (cycle of 4) is regular (degree 2)."""
    assert c4_graph.check_regular_graph() is True

def test_k4_graph_is_regular(k4_graph):
    """Test case: K4 (complete graph) is regular (degree 3)."""
    assert k4_graph.check_regular_graph() is True

def test_path_graph_p3_is_not_regular(path_graph_p3):
    """Test case: P3 (path graph 1-2-3) is not regular (degrees are 1, 2, 1)."""
    assert path_graph_p3.check_regular_graph() is False

def test_non_regular_graph_with_more_vertices():
    """
    Test case: Create a custom non-regular graph (e.g., star graph K1,3)
    Center vertex (1) connected to 2, 3, 4. Leaves (2, 3, 4) are isolated.
    Degrees: 3, 1, 1, 1.
    """
    g = Graph()
    g.vertices = {1, 2, 3, 4}
    g.edges = [
        SimpleVertex(1, 2),
        SimpleVertex(1, 3),
        SimpleVertex(1, 4),
    ]
    
    # Valencies should be [3, 1, 1, 1]. Set size is 2. Should return False.
    assert g.check_regular_graph() is False
