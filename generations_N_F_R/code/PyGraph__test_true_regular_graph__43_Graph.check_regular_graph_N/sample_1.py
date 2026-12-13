import pytest
from typing import List, Dict

# --- Mock Dependencies for Testing ---
# Since SimpleVertex is used within the method but not provided, we mock it
# to allow the Graph class to function during testing.
class SimpleVertex:
    """Mock implementation of SimpleVertex."""
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id
    
    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.vertex_id == other.vertex_id
        # Allow comparison against the ID itself if the underlying system does that
        return self.vertex_id == other

# Mock Edge structure
class Edge:
    """Mock implementation of the Edge structure used in self.edges."""
    def __init__(self, v_a, v_b):
        self.vertex_a = v_a
        self.vertex_b = v_b

# --- Target Class (Copied from context for completeness) ---
class Graph:
    def __init__(self):
        self.vertices: Dict = dict()
        self.edges: List[Edge] = []
        
    def add_vertex(self, vertex_id):
        self.vertices[vertex_id] = True

    def add_edge(self, v_a_id, v_b_id):
        # We rely on SimpleVertex for the actual comparison in the method
        self.edges.append(Edge(SimpleVertex(v_a_id), SimpleVertex(v_b_id)))

    def check_regular_graph(self):
        """
        Método que verifica a regularidade de um grafo.
        """
        valency = []

        for i in self.vertices:
            v = 0
            # Note: The original code uses SimpleVertex(i), so we must follow that pattern
            aux = SimpleVertex(i)
            for j in self.edges:
                # Check if the current vertex 'i' is incident to the edge 'j'
                if aux == j.vertex_a or aux == j.vertex_b:
                    v += 1
            valency.append(v)
        
        # If there are no vertices, valency is empty, len(set([])) is 0. 0 <= 1 is True (regular)
        return len(set(valency)) <= 1

# --- Pytest Test Suite ---

@pytest.fixture
def empty_graph():
    """Fixture for an empty graph (0 vertices)."""
    g = Graph()
    return g

@pytest.fixture
def single_vertex_graph():
    """Fixture for a graph with 1 vertex and 0 edges."""
    g = Graph()
    g.add_vertex(1)
    return g

@pytest.fixture
def regular_k4_graph():
    """Fixture for a complete graph K4 (4 vertices, degree 3)."""
    g = Graph()
    v_ids = [1, 2, 3, 4]
    for vid in v_ids:
        g.add_vertex(vid)
    
    # Add all 6 edges
    edges = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
    for u, v in edges:
        g.add_edge(u, v)
    return g

@pytest.fixture
def non_regular_graph_path3():
    """Fixture for a non-regular path graph P3 (degrees 1, 2, 1)."""
    g = Graph()
    # Vertices 1, 2, 3
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    
    # Edges (1-2, 2-3)
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    return g

@pytest.fixture
def regular_disconnected_graph():
    """Fixture for a graph consisting of two separate K2 components (degrees 1, 1, 1, 1)."""
    g = Graph()
    # Vertices 1, 2, 3, 4
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    g.add_vertex(4)
    
    # Edges (1-2) and (3-4)
    g.add_edge(1, 2)
    g.add_edge(3, 4)
    return g

def test_check_regular_graph_empty_graph(empty_graph):
    """Test case: An empty graph (0 vertices) is trivially regular."""
    assert empty_graph.check_regular_graph() is True

def test_check_regular_graph_single_vertex(single_vertex_graph):
    """Test case: A graph with one vertex (0 edges) is regular."""
    assert single_vertex_graph.check_regular_graph() is True

def test_check_regular_graph_complete_regular_graph(regular_k4_graph):
    """Test case: A known regular graph (K4, all degrees 3)."""
    assert regular_k4_graph.check_regular_graph() is True

def test_check_regular_graph_non_regular_graph(non_regular_graph_path3):
    """Test case: A non-regular graph (degrees 1, 2, 1)."""
    assert non_regular_graph_path3.check_regular_graph() is False

def test_check_regular_graph_disconnected_regular_graph(regular_disconnected_graph):
    """Test case: A graph composed of multiple regular components (all degrees 1)."""
    assert regular_disconnected_graph.check_regular_graph() is True

def test_check_regular_graph_complex_regular_graph_cycle_4():
    """
    Test case: C4 graph (cycle of 4 vertices, all degrees 2).
    1-2, 2-3, 3-4, 4-1
    """
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    g.add_vertex(4)
    
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.add_edge(3, 4)
    g.add_edge(4, 1)
    
    assert g.check_regular_graph() is True
