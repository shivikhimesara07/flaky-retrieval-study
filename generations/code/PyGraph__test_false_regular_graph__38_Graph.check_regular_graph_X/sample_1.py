import pytest
from py_graph_t.Graph import Graph
# Assuming SimpleVertex is needed for the Graph method logic to function correctly
# We must import it if it's used internally by the method under test.
# Since the original code relies on it, we assume it's available in the execution context.
from py_graph_t.SimpleVertex import SimpleVertex 

class TestGraphCheckRegularGraph:
    
    @pytest.fixture
    def empty_graph(self):
        g = Graph()
        # Graph with no vertices or edges
        return g

    def test_empty_graph_is_regular(self, empty_graph):
        """Tests that a graph with no vertices is considered regular (vacuously true)."""
        assert empty_graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self):
        """Tests that a graph with one vertex (no edges) is regular (degree 0)."""
        g = Graph()
        g.vertices['A'] = 'A' # Simulate adding a vertex
        assert g.check_regular_graph() is True

    def test_complete_graph_k3_is_regular(self):
        """Tests a fully connected graph K3 (Triangle), where all degrees are 2."""
        g = Graph()
        g.vertices['A'] = 'A'
        g.vertices['B'] = 'B'
        g.vertices['C'] = 'C'
        
        # Edges: (A, B), (B, C), (C, A)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'A', 'vertex_b': 'B'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'B', 'vertex_b': 'C'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'C', 'vertex_b': 'A'}))
        
        assert g.check_regular_graph() is True

    def test_cycle_graph_c4_is_regular(self):
        """Tests a cycle graph C4, where all degrees are 2."""
        g = Graph()
        g.vertices['A'] = 'A'
        g.vertices['B'] = 'B'
        g.vertices['C'] = 'C'
        g.vertices['D'] = 'D'
        
        # Edges: (A, B), (B, C), (C, D), (D, A)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'A', 'vertex_b': 'B'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'B', 'vertex_b': 'C'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'C', 'vertex_b': 'D'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'D', 'vertex_b': 'A'}))
        
        assert g.check_regular_graph() is True

    def test_path_graph_p4_is_not_regular(self):
        """Tests a path graph P4 (A-B-C-D), degrees are 1, 2, 2, 1."""
        g = Graph()
        g.vertices['A'] = 'A'
        g.vertices['B'] = 'B'
        g.vertices['C'] = 'C'
        g.vertices['D'] = 'D'
        
        # Edges: (A, B), (B, C), (C, D)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'A', 'vertex_b': 'B'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'B', 'vertex_b': 'C'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'C', 'vertex_b': 'D'}))
        
        assert g.check_regular_graph() is False

    def test_non_regular_structure_unequal_degrees(self):
        """Tests a graph where degrees are explicitly varied (e.g., degrees 1 and 3)."""
        g = Graph()
        g.vertices['A'] = 'A'
        g.vertices['B'] = 'B'
        g.vertices['C'] = 'C'
        g.vertices['D'] = 'D'
        
        # A has degree 1 (connected to B)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'A', 'vertex_b': 'B'}))
        
        # B has degree 3 (connected to A, C, D)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'B', 'vertex_b': 'C'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'B', 'vertex_b': 'D'}))
        
        # C and D have degree 1
        assert g.check_regular_graph() is False

    def test_disconnected_graph_regular(self):
        """Tests two separate edges (K2 + K2). All vertices have degree 1."""
        g = Graph()
        g.vertices['A'] = 'A'
        g.vertices['B'] = 'B'
        g.vertices['C'] = 'C'
        g.vertices['D'] = 'D'
        
        # Component 1: (A, B)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'A', 'vertex_b': 'B'}))
        # Component 2: (C, D)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'C', 'vertex_b': 'D'}))
        
        assert g.check_regular_graph() is True

    def test_disconnected_graph_non_regular(self):
        """Tests a graph with one edge and one isolated vertex (degree 1 and 0)."""
        g = Graph()
        g.vertices['A'] = 'A'
        g.vertices['B'] = 'B'
        g.vertices['C'] = 'C' # Isolated vertex
        
        # Edge: (A, B)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'A', 'vertex_b': 'B'}))
        
        # Degrees: A=1, B=1, C=0
        assert g.check_regular_graph() is False
