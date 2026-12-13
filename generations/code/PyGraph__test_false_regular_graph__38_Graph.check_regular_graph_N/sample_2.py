import pytest
from unittest.mock import MagicMock, Mock

# --- Dependency Mocking ---
# Since SimpleVertex is used by Graph but not provided, we must define a mock
# that satisfies the comparison logic used in Graph.check_regular_graph.

class SimpleVertex:
    """Mock class representing a vertex used in the edge list."""
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id

    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.vertex_id == other.vertex_id
        return False

    def __repr__(self):
        return f"SimpleVertex({self.vertex_id})"

# --- Target Class (Re-creation for testing context) ---
class Graph:
    def __init__(self):
        self.vertices = dict()  # {vertex_id: SimpleVertex instance}
        self.edges = []         # [(SimpleVertex A, SimpleVertex B), ...]
        pass

    def add_vertex(self, vertex_id):
        """Helper method for setup."""
        if vertex_id not in self.vertices:
            self.vertices[vertex_id] = SimpleVertex(vertex_id)

    def add_edge(self, v1_id, v2_id):
        """Helper method for setup."""
        # Ensure vertices exist before adding edges
        if v1_id not in self.vertices:
            self.add_vertex(v1_id)
        if v2_id not in self.vertices:
            self.add_vertex(v2_id)

        v1 = self.vertices[v1_id]
        v2 = self.vertices[v2_id]
        self.edges.append((v1, v2))

    def check_regular_graph(self):
        """
        Método que verifica a regularidade de um grafo.
        (The function under test)
        """
        valency = []

        for i in self.vertices:
            v = 0
            # We need a SimpleVertex representing the current vertex 'i' for comparison
            # Since self.vertices[i] is already a SimpleVertex, we can use it directly 
            # or create a proxy if the original code required a separate instance.
            # Following the original code structure:
            aux = SimpleVertex(i) 
            
            for j_a, j_b in self.edges:
                # Check if the current vertex (aux) is an endpoint of the edge
                if aux == j_a or aux == j_b:
                    v += 1
            valency.append(v)
        
        # A graph is regular if the set of all valencies has a size of 0 or 1
        return len(set(valency)) <= 1


# --- Pytest Test Cases ---

def test_empty_graph_is_regular():
    """
    Test Case: An empty graph (no vertices) should be considered regular.
    """
    g = Graph()
    assert g.check_regular_graph() is True

def test_single_vertex_graph_is_regular():
    """
    Test Case: A graph with only one vertex (zero edges) is regular (degree 0).
    """
    g = Graph()
    g.add_vertex(1)
    assert g.check_regular_graph() is True

def test_complete_regular_graph_k4():
    """
    Test Case: A complete graph K4 (4 vertices, 6 edges). 
    All vertices have degree 3.
    """
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    g.add_vertex(4)
    
    # K4 edges
    g.add_edge(1, 2)
    g.add_edge(1, 3)
    g.add_edge(1, 4)
    g.add_edge(2, 3)
    g.add_edge(2, 4)
    g.add_edge(3, 4)
    
    assert g.check_regular_graph() is True

def test_cycle_regular_graph_c4():
    """
    Test Case: A cycle graph C4 (4 vertices, 4 edges). 
    All vertices have degree 2.
    """
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    g.add_vertex(4)
    
    # Edges forming a cycle 1-2-3-4-1
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.add_edge(3, 4)
    g.add_edge(4, 1)
    
    assert g.check_regular_graph() is True

def test_irregular_graph_dangling_end():
    """
    Test Case: A path graph P3 (3 vertices, 2 edges). 
    Degrees are 1, 2, 1. This is irregular.
    """
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    
    # Edges: 1-2, 2-3
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    
    # Degrees: 1 (1), 2 (2), 3 (1)
    assert g.check_regular_graph() is False

def test_irregular_graph_mixed_degrees():
    """
    Test Case: A graph where vertices clearly have different degrees.
    (1-2, 2-3, 1-3). Degrees are 2, 2, 2 (Wait, this is K3, which is regular).
    Let's make one that is definitely irregular:
    1-2, 1-3, 2-3, 3-4.
    Degrees: 1(2), 2(2), 3(3), 4(1). Irregular.
    """
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    g.add_vertex(4)

    g.add_edge(1, 2)
    g.add_edge(1, 3)
    g.add_edge(2, 3)
    g.add_edge(3, 4)

    # Degrees:
    # 1: (1-2, 1-3) -> 2
    # 2: (1-2, 2-3) -> 2
    # 3: (1-3, 2-3, 3-4) -> 3
    # 4: (3-4) -> 1
    
    assert g.check_regular_graph() is False

def test_disconnected_regular_graph():
    """
    Test Case: A graph composed of two disconnected C3 components. 
    All vertices have degree 2.
    """
    g = Graph()
    # Component 1: 1, 2, 3 (K3)
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.add_edge(3, 1)

    # Component 2: 4, 5, 6 (K3)
    g.add_vertex(4)
    g.add_vertex(5)
    g.add_vertex(6)
    g.add_edge(4, 5)
    g.add_edge(5, 6)
    g.add_edge(6, 4)
    
    # All degrees are 2. The graph is regular.
    assert g.check_regular_graph() is True

def test_self_loop_counting_degree():
    """
    Test Case: Graph containing a self-loop (assuming the implementation counts 
    it as two incident edges for the vertex).
    
    Since the implementation checks if the vertex is an endpoint of the edge tuple,
    a self-loop (A, A) will increase the degree of A by 2.
    """
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    
    # Edge 1: 1-2 (Degree 1 for both)
    g.add_edge(1, 2)
    
    # Edge 2: 1-1 (Self loop - adds 2 to degree of 1)
    g.edges.append((g.vertices[1], g.vertices[1]))
    
    # Degrees:
    # 1: (1-2) + (1-1) -> 1 + 2 = 3
    # 2: (1-2) -> 1
    
    # Not regular
    assert g.check_regular_graph() is False
