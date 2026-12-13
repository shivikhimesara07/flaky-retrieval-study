import pytest
from py_graph_t.Graph import Graph
from typing import List

# --- Mocking necessary external components for testing ---
# Since the provided implementation uses SimpleVertex, we must define a mock
# that satisfies the usage pattern in the method under test.
class MockSimpleVertex:
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id
    
    def __eq__(self, other):
        # This mimics the check used in the Graph method: aux == j.vertex_a
        return isinstance(other, MockSimpleVertex) and self.vertex_id == other.vertex_id

# We need a mock Edge structure as well
class MockEdge:
    def __init__(self, vertex_a, vertex_b):
        self.vertex_a = MockSimpleVertex(vertex_a)
        self.vertex_b = MockSimpleVertex(vertex_b)

# --- Test Suite ---

@pytest.fixture
def setup_graph() -> Graph:
    """Fixture to provide a clean Graph instance."""
    g = Graph()
    # Initialize vertices for testing
    g.vertices = {'A', 'B', 'C', 'D'}
    return g

def test_regular_graph_cycle_c4():
    """Test a 4-cycle graph (C4), which is 2-regular."""
    g = Graph()
    g.vertices = {'A', 'B', 'C', 'D'}
    
    # Edges: A-B, B-C, C-D, D-A (all degree 2)
    g.edges = [
        MockEdge('A', 'B'),
        MockEdge('B', 'C'),
        MockEdge('C', 'D'),
        MockEdge('D', 'A'),
    ]
    
    # All vertices have degree 2
    assert g.check_regular_graph() is True

def test_regular_graph_complete_k3():
    """Test a complete graph K3 (a triangle), which is 2-regular."""
    g = Graph()
    g.vertices = {'A', 'B', 'C'}
    
    # Edges: A-B, B-C, C-A (all degree 2)
    g.edges = [
        MockEdge('A', 'B'),
        MockEdge('B', 'C'),
        MockEdge('C', 'A'),
    ]
    
    assert g.check_regular_graph() is True

def test_regular_graph_null_graph():
    """Test a graph with vertices but no edges (0-regular)."""
    g = Graph()
    g.vertices = {'A', 'B', 'C'}
    g.edges = []
    
    # All vertices have degree 0
    assert g.check_regular_graph() is True

def test_non_regular_graph_path_p4():
    """Test a path graph P4 (A-B-C-D). Degrees are 1, 2, 2, 1."""
    g = Graph()
    g.vertices = {'A', 'B', 'C', 'D'}
    
    # Edges: A-B, B-C, C-D
    g.edges = [
        MockEdge('A', 'B'),
        MockEdge('B', 'C'),
        MockEdge('C', 'D'),
    ]
    
    # Degrees: A=1, B=2, C=2, D=1. Not all equal.
    assert g.check_regular_graph() is False

def test_non_regular_graph_star_graph():
    """Test a star graph (one central vertex connected to others). Degrees are 3, 1, 1, 1."""
    g = Graph()
    g.vertices = {'Center', 'A', 'B', 'C'}
    
    # Edges: Center-A, Center-B, Center-C
    g.edges = [
        MockEdge('Center', 'A'),
        MockEdge('Center', 'B'),
        MockEdge('Center', 'C'),
    ]
    
    # Degrees: Center=3, A=1, B=1, C=1. Not all equal.
    assert g.check_regular_graph() is False

def test_empty_graph():
    """Test a graph with no vertices and no edges."""
    g = Graph()
    g.vertices = {}
    g.edges = []
    
    # The valency list will be empty. len(set([])) is 1 (if Python implementation handles it) or 0.
    # In the provided code: `valency = []` -> loop doesn't run -> `len(set([])) <= 1` (0 <= 1) is True.
    assert g.check_regular_graph() is True

def test_single_vertex_graph():
    """Test a graph with exactly one vertex (0-regular)."""
    g = Graph()
    g.vertices = {'A'}
    g.edges = []
    
    # Loop runs once, degree is 0. valency = [0]. len(set([0])) = 1. 1 <= 1 is True.
    assert g.check_regular_graph() is True
