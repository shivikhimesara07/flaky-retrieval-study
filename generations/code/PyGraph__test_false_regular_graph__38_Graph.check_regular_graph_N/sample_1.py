import pytest
from unittest.mock import MagicMock

# --- Mock/Dependency Setup ---
# We need to define the minimal structure required for Graph.check_regular_graph
# to run without external files.

class SimpleVertex:
    """Minimal mock of SimpleVertex required by the function under test."""
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id

    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.vertex_id == other.vertex_id
        # Assume edges store integer IDs for comparison
        if isinstance(other, int):
            return self.vertex_id == other
        return False

class Graph:
    def __init__(self):
        self.vertices = dict()
        self.edges = []
        pass

    def check_regular_graph(self):
        """
        Método que verifica a regularidade de um grafo.

        Retorno:
        ----------
        True: Se o grafo for regular.

        False: Se o grafo não for regular.
        """
        valency = []

        for i in self.vertices:
            v = 0
            # Note: We must use the mock SimpleVertex defined above
            aux = SimpleVertex(i)
            for j in self.edges:
                # Assume j is an edge object with vertex_a and vertex_b attributes
                if aux == j.vertex_a or aux == j.vertex_b:
                    v += 1
            valency.append(v)
        
        # The condition is len(set(valency)) <= 1
        # This handles both empty list (len=0) and lists of equal values (len=1)
        return len(set(valency)) <= 1

# --- Test Implementation ---

@pytest.fixture
def g_empty_graph():
    """Fixture for a graph with 0 vertices and 0 edges."""
    g = Graph()
    return g

@pytest.fixture
def g_single_vertex():
    """Fixture for a graph with 1 vertex and 0 edges."""
    g = Graph()
    g.vertices = {1}
    return g

def create_edge(u, v):
    """Helper function to create a mock edge object."""
    # We use SimpleVertex instances for the edge endpoints to match the logic
    # where `aux == j.vertex_a` is used.
    class MockEdge:
        def __init__(self, u, v):
            self.vertex_a = SimpleVertex(u)
            self.vertex_b = SimpleVertex(v)
    return MockEdge(u, v)

def test_empty_graph_is_regular(g_empty_graph):
    """Test case: An empty graph is considered regular (valency list is empty)."""
    assert g_empty_graph.check_regular_graph() is True

def test_single_vertex_graph_is_regular(g_single_vertex):
    """Test case: A graph with one vertex (0 degree) is regular."""
    assert g_single_vertex.check_regular_graph() is True

def test_regular_graph_k3(g_empty_graph):
    """
    Test case: Complete graph K3 (Triangle). All vertices have degree 2.
    Expected: True.
    """
    g = g_empty_graph
    g.vertices = {1, 2, 3}
    
    # Edges: (1, 2), (2, 3), (3, 1)
    g.edges.append(create_edge(1, 2))
    g.edges.append(create_edge(2, 3))
    g.edges.append(create_edge(3, 1))
    
    assert g.check_regular_graph() is True

def test_regular_graph_c4(g_empty_graph):
    """
    Test case: Cycle graph C4 (Square). All vertices have degree 2.
    Expected: True.
    """
    g = g_empty_graph
    g.vertices = {1, 2, 3, 4}
    
    # Edges: (1, 2), (2, 3), (3, 4), (4, 1)
    g.edges.append(create_edge(1, 2))
    g.edges.append(create_edge(2, 3))
    g.edges.append(create_edge(3, 4))
    g.edges.append(create_edge(4, 1))
    
    assert g.check_regular_graph() is True

def test_non_regular_graph_path_p3(g_empty_graph):
    """
    Test case: Path graph P3 (1-2-3). Degrees are 1, 2, 1.
    Expected: False.
    """
    g = g_empty_graph
    g.vertices = {1, 2, 3}
    
    # Edges: (1, 2), (2, 3)
    g.edges.append(create_edge(1, 2))
    g.edges.append(create_edge(2, 3))
    
    # Valencies: Vertex 1 (1), Vertex 2 (2), Vertex 3 (1)
    assert g.check_regular_graph() is False

def test_non_regular_graph_star_graph(g_empty_graph):
    """
    Test case: Star graph (Center connected to two leaves). Degrees are 3, 1, 1.
    Expected: False.
    """
    g = g_empty_graph
    g.vertices = {1, 2, 3} # 1 is center
    
    # Edges: (1, 2), (1, 3)
    g.edges.append(create_edge(1, 2))
    g.edges.append(create_edge(1, 3))
    
    # Valencies: Vertex 1 (2), Vertex 2 (1), Vertex 3 (1)
    assert g.check_regular_graph() is False

def test_graph_with_isolated_vertices_is_not_regular(g_empty_graph):
    """
    Test case: Graph containing isolated vertices and edges.
    Vertices: {1, 2, 3, 4}. Edges: (1, 2).
    Valencies: 1 (1), 2 (1), 3 (0), 4 (0).
    Expected: False.
    """
    g = g_empty_graph
    g.vertices = {1, 2, 3, 4}
    
    # Edges: (1, 2)
    g.edges.append(create_edge(1, 2))
    
    # Valencies: [1, 1, 0, 0]. Set size is 2.
    assert g.check_regular_graph() is False
