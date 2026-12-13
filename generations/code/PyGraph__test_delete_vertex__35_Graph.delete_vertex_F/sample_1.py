import pytest
from py_graph_t.Graph import Graph
from py_graph_t.exceptions.GraphException import VertexNotExistsException
# Assuming the implementation of Graph relies on some internal data structure
# that is accessible for verification (e.g., self.vertices, self.edges)

@pytest.fixture
def g():
    """Fixture providing a fresh Graph instance."""
    return Graph()

def test_delete_vertex_basic_success(g):
    """
    Test case where a vertex is successfully deleted, and connected edges are removed.
    """
    # Setup: Add vertices and edges
    g.vertices['A'] = 'Vértice A'
    g.vertices['B'] = 'Vértice B'
    # Simulating edges connected to 'A'
    g.edges = [
        {'u': 'A', 'v': 'B', 'weight': 1},
        {'u': 'B', 'v': 'C', 'weight': 2}
    ]

    # Action
    removed_info = g.delete_vertex('A')

    # Assertions
    assert 'A' not in g.vertices
    # Check that the vertex information returned is correct
    assert str(removed_info) == 'Vértice A'
    # Check that edges connected to 'A' (the first edge) were removed
    assert len(g.edges) == 1
    assert g.edges[0]['u'] == 'B' # The remaining edge

def test_delete_vertex_no_connected_edges(g):
    """
    Test case where the vertex exists but has no edges connected to it.
    """
    # Setup: Add vertex, but no edges referencing it
    g.vertices['A'] = 'Vértice A'
    g.edges = [
        {'u': 'B', 'v': 'C', 'weight': 1},
    ]

    # Action
    removed_info = g.delete_vertex('A')

    # Assertions
    assert 'A' not in g.vertices
    assert len(g.edges) == 1 # Edges should remain unchanged
    assert str(removed_info) == 'Vértice A'

def test_delete_vertex_delete_last_vertex(g):
    """
    Test case where the only vertex is deleted.
    """
    # Setup
    g.vertices['A'] = 'Vértice A'
    g.edges = []

    # Action
    removed_info = g.delete_vertex('A')

    # Assertions
    assert len(g.vertices) == 0
    assert len(g.edges) == 0
    assert str(removed_info) == 'Vértice A'

def test_delete_vertex_non_existent_vertex_raises_exception(g):
    """
    Test case where the specified vertex does not exist, raising VertexNotExistsException.
    """
    # Setup (g is initialized with no vertices)

    # Action & Assertion
    with pytest.raises(VertexNotExistsException):
        g.delete_vertex('Z')

def test_delete_vertex_multiple_edges_removed(g):
    """
    Test case ensuring all edges connected to the vertex are correctly removed
    (Testing the reverse iteration logic).
    """
    # Setup
    g.vertices['A'] = 'Vértice A'
    g.vertices['B'] = 'Vértice B'
    g.vertices['C'] = 'Vértice C'
    # Edges: A-B, A-C, B-C
    g.edges = [
        {'u': 'A', 'v': 'B', 'weight': 1},
        {'u': 'B', 'v': 'C', 'weight': 2},
        {'u': 'A', 'v': 'C', 'weight': 3},
    ]

    # Action
    g.delete_vertex('A')

    # Assertions
    # A was removed
    assert 'A' not in g.vertices
    # Edges involving A (the first and third) should be gone.
    # Only the B-C edge should remain.
    assert len(g.edges) == 1
    assert g.edges[0]['u'] == 'B'
