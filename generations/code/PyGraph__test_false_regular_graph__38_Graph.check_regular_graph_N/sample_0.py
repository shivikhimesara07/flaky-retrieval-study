import pytest
from unittest.mock import Mock
from py_graph_t.Graph import Graph

# --- Mocking required dependencies ---
# Since SimpleVertex is used internally by the Graph class, we must define a minimal
# mock that allows the provided logic (aux == j.vertex_a) to work.
class SimpleVertex:
    """Minimal mock implementation of SimpleVertex used for testing."""
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id

    def __eq__(self, other):
        # Assuming comparison happens based on the underlying ID
        if isinstance(other, SimpleVertex):
            return self.vertex_id == other.vertex_id
        return False

# --- Fixture Setup ---

@pytest.fixture
def empty_graph():
    """Graph with vertices but no edges."""
    g = Graph()
    g.vertices = {1, 2, 3}
    g.edges = []
    return g

@pytest.fixture
def regular_graph_k3():
    """A complete graph (K3), which is 2-regular."""
    g = Graph()
    g.vertices = {1, 2, 3}
    
    # Edges are mock objects that adhere to the structure needed by the function
    e1 = Mock()
    e1.vertex_a = SimpleVertex(1)
    e1.vertex_b = SimpleVertex(2)
    
    e2 = Mock()
    e2.vertex_a = SimpleVertex(2)
    e2.vertex_b = SimpleVertex(3)
    
    e3 = Mock()
    e3.vertex_a = SimpleVertex(3)
    e3.vertex_b = SimpleVertex(1)

    g.edges = [e1, e2, e3]
    return g

@pytest.fixture
def non_regular_graph_p3():
    """A path graph (P3), which is not regular."""
    g = Graph()
    g.vertices = {1, 2, 3}
    
    # Vertex 2 has degree 2. Vertices 1 and 3 have degree 1.
    e1 = Mock()
    e1.vertex_a = SimpleVertex(1)
    e1.vertex_b = SimpleVertex(2)
    
    e2 = Mock()
    e2.vertex_a = SimpleVertex(2)
    e2.vertex_b = SimpleVertex(3)

    g.edges = [e1, e2]
    return g

@pytest.fixture
def zero_vertex_graph():
    """An empty graph (no vertices)."""
    g = Graph()
    g.vertices = {}
    g.edges = []
    return g

# --- Test Cases ---

def test_empty_graph_is_regular(zero_vertex_graph):
    """
    Test case: A graph with zero vertices (valency list is empty).
    Should return True as len(set([])) is 0, which is <= 1.
    """
    assert zero_vertex_graph.check_regular_graph() is True

def test_all_zero_edges_is_regular(empty_graph):
    """
    Test case: A graph with multiple vertices but zero edges (Null graph).
    All vertices have degree 0, which is a regular graph.
    """
    assert empty_graph.check_regular_graph() is True

def test_regular_graph_k3_is_regular(regular_graph_k3):
    """
    Test case: A complete graph (K3). All vertices have degree 2.
    """
    assert regular_graph_k3.check_regular_graph() is True

def test_non_regular_path_graph_is_not_regular(non_regular_graph_p3):
    """
    Test case: A path graph (P3). Degrees are [1, 2, 1].
    The set of valencies has size 2, so it is not regular.
    """
    assert non_regular_graph_p3.check_regular_graph() is False

def test_regular_graph_with_four_vertices_and_edges_is_regular():
    """
    Test case: A square graph (C4). All vertices have degree 2.
    """
    g = Graph()
    g.vertices = {1, 2, 3, 4}
    
    # Edges: (1, 2), (2, 3), (3, 4), (4, 1)
    e1 = Mock(); e1.vertex_a = SimpleVertex(1); e1.vertex_b = SimpleVertex(2)
    e2 = Mock(); e2.vertex_a = SimpleVertex(2); e2.vertex_b = SimpleVertex(3)
    e3 = Mock(); e3.vertex_a = SimpleVertex(3); e3.vertex_b = SimpleVertex(4)
    e4 = Mock(); e4.vertex_a = SimpleVertex(4); e4.vertex_b = SimpleVertex(1)

    g.edges = [e1, e2, e3, e4]
    
    assert g.check_regular_graph() is True

def test_non_regular_graph_two_edges_unequal_degrees():
    """
    Test case: Two vertices connected, one isolated. Degrees [1, 1, 0].
    """
    g = Graph()
    g.vertices = {1, 2, 3}
    
    # Edges: (1, 2)
    e1 = Mock()
    e1.vertex_a = SimpleVertex(1)
    e1.vertex_b = SimpleVertex(2)
    
    g.edges = [e1]
    
    assert g.check_regular_graph() is False
