import pytest
from py_graph_t.Graph import Graph

# --- Mock Classes to satisfy dependencies of the Graph structure ---
# Since we don't have the full py_graph_t environment, we must mock
# the objects that Graph.check_regular_graph relies on (SimpleVertex and Edge).

class SimpleVertex:
    """Mock implementation of SimpleVertex."""
    def __init__(self, identifier):
        self.identifier = identifier
    
    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.identifier == other.identifier
        return False
    
    # Allow comparison against identifiers if the graph logic implicitly does this
    def __eq__(self, identifier):
        return self.identifier == identifier

class Edge:
    """Mock implementation of an Edge object."""
    def __init__(self, vertex_a_id, vertex_b_id):
        self.vertex_a = SimpleVertex(vertex_a_id)
        self.vertex_b = SimpleVertex(vertex_b_id)

# --- Test Suite ---

class TestGraphRegularity:
    
    def setup_graph(self, vertices_map, edges_list):
        """Helper to set up the Graph state for testing."""
        g = Graph()
        
        # 1. Set vertices
        # The Graph implementation iterates over self.vertices. We use a dictionary 
        # where the keys are identifiers (e.g., 'a', 'b') and values are dummy objects.
        g.vertices = {v_id: True for v_id in vertices_map}
        
        # 2. Set edges
        g.edges = edges_list
        
        return g

    def test_regular_complete_graph(self):
        """Test a complete graph (K4), which is regular (degree 3)."""
        # Vertices: a, b, c, d
        vertices = ['a', 'b', 'c', 'd']
        
        # Edges (all pairs)
        edges = [
            Edge('a', 'b'), Edge('a', 'c'), Edge('a', 'd'),
            Edge('b', 'c'), Edge('b', 'd'),
            Edge('c', 'd')
        ]
        
        graph = self.setup_graph(vertices, edges)
        
        assert graph.check_regular_graph() is True

    def test_regular_cycle_graph(self):
        """Test a cycle graph (C4), which is regular (degree 2)."""
        # Vertices: 1, 2, 3, 4
        vertices = [1, 2, 3, 4]
        
        # Edges forming a cycle: (1-2), (2-3), (3-4), (4-1)
        edges = [
            Edge(1, 2), Edge(2, 3), Edge(3, 4), Edge(4, 1)
        ]
        
        graph = self.setup_graph(vertices, edges)
        
        assert graph.check_regular_graph() is True

    def test_regular_empty_graph(self):
        """Test an empty graph (zero vertices). Should be considered regular."""
        graph = Graph()
        # self.vertices is empty. valency list will be empty. len(set([])) is 0. 0 <= 1 is True.
        assert graph.check_regular_graph() is True

    def test_regular_single_vertex_graph(self):
        """Test a graph with one vertex and no edges. Should be regular (degree 0)."""
        vertices = ['a']
        edges = []
        
        graph = self.setup_graph(vertices, edges)
        
        assert graph.check_regular_graph() is True

    def test_not_regular_asymmetric_degrees(self):
        """Test a graph where vertex degrees are unequal (e.g., degrees 3 and 1)."""
        # Vertices: A, B, C
        vertices = ['A', 'B', 'C']
        
        # Edges: A-B, A-C, B-C (A=2, B=2, C=2) - Wait, this is K3, which is regular.
        
        # Let's create a path graph P3: A-B-C
        # Degrees: A=1, B=2, C=1. This is NOT regular.
        edges = [
            Edge('A', 'B'), 
            Edge('B', 'C')
        ]
        
        graph = self.setup_graph(vertices, edges)
        
        assert graph.check_regular_graph() is False
        
    def test_not_regular_complex_disparity(self):
        """Test a graph where degrees are 1, 2, and 3."""
        # Vertices: A, B, C, D
        vertices = ['A', 'B', 'C', 'D']
        
        # A connected to B, C, D (Degree 3)
        # B connected to A (Degree 1)
        # C connected to A and D (Degree 2)
        # D connected to A and C (Degree 2)
        # Wait, this is a 3-cycle (A-C-D) plus a leaf (B).
        
        edges = [
            Edge('A', 'B'), # A: 1, B: 1
            Edge('A', 'C'), # A: 2, C: 1
            Edge('A', 'D'), # A: 3, D: 1
            Edge('C', 'D')  # C: 2, D: 2
        ]
        
        # Degrees: A=3, B=1, C=2, D=2. Definitely not regular.
        graph = self.setup_graph(vertices, edges)
        
        assert graph.check_regular_graph() is False
