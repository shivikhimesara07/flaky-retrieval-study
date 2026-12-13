import pytest
from py_graph_t.Graph import Graph
# Note: We assume SimpleVertex is available in the testing environment
# as it is required by the function under test.
from py_graph_t.SimpleVertex import SimpleVertex 

class TestGraphCheckRegularGraph:
    """
    Tests for Graph.check_regular_graph().
    """

    def setup_graph(self, vertices_list, edges_list):
        """
        Helper to manually set up the graph state.
        vertices_list: list of vertex identifiers (e.g., 'A', 'B').
        edges_list: list of tuples (v1, v2).
        """
        g = Graph()
        # Manually populate vertices dict as required by the function
        g.vertices = {v: None for v in vertices_list}
        # Manually populate edges list
        g.edges = []
        
        # Create mock edges structure required by the function's logic
        for v1, v2 in edges_list:
            # The function relies on comparing 'aux' (a SimpleVertex instance) 
            # against j.vertex_a or j.vertex_b.
            # We must mock the structure of the edge objects.
            
            # For testing purposes, we will assume the edges are objects 
            # that hold the vertex identifiers (v1, v2) and are comparable 
            # to SimpleVertex objects.
            
            class MockEdge:
                def __init__(self, v1, v2):
                    self.vertex_a = v1
                    self.vertex_b = v2
            
            g.edges.append(MockEdge(v1, v2))
        return g

    def test_regular_complete_graph(self):
        # K3 (Triangle): A-B, B-C, C-A. All degrees are 2.
        vertices = ['A', 'B', 'C']
        edges = [('A', 'B'), ('B', 'C'), ('C', 'A')]
        g = self.setup_graph(vertices, edges)
        
        # Expected degree for all nodes is 2
        assert g.check_regular_graph() is True

    def test_regular_disconnected_graph(self):
        # Two isolated pairs: A-B and C-D. Degrees are 1, 1, 1, 1.
        vertices = ['A', 'B', 'C', 'D']
        edges = [('A', 'B'), ('C', 'D')]
        g = self.setup_graph(vertices, edges)
        
        # All degrees are 1
        assert g.check_regular_graph() is True

    def test_regular_empty_graph(self):
        # No vertices, no edges.
        g = Graph()
        assert g.check_regular_graph() is True

    def test_regular_isolated_vertices(self):
        # V > 1, E = 0. All degrees are 0.
        vertices = ['A', 'B', 'C']
        edges = []
        g = self.setup_graph(vertices, edges)
        
        # All degrees are 0
        assert g.check_regular_graph() is True

    def test_non_regular_graph_two_degrees(self):
        # Path graph P3: A-B, B-C. Degrees: A=1, B=2, C=1.
        vertices = ['A', 'B', 'C']
        edges = [('A', 'B'), ('B', 'C')]
        g = self.setup_graph(vertices, edges)
        
        # Degrees are [1, 2, 1]. Not regular.
        assert g.check_regular_graph() is False

    def test_non_regular_graph_mixed_degrees(self):
        # Edges: A-B, B-C, A-C. (Triangle + an extra edge that doesn't exist here, 
        # let's make it clear non-regular).
        # A-B, C-D. A=1, B=1, C=1, D=1. Wait, that is regular.
        
        # Let's make it non-regular:
        # A-B, A-C. Vertices: A, B, C. Degrees: A=2, B=1, C=1.
        vertices = ['A', 'B', 'C']
        edges = [('A', 'B'), ('A', 'C')]
        g = self.setup_graph(vertices, edges)
        
        # Degrees are [2, 1, 1]. Not regular.
        assert g.check_regular_graph() is False

    def test_single_vertex_graph(self):
        # Single vertex, 0 edges. Degree 0. Should be regular.
        vertices = ['A']
        edges = []
        g = self.setup_graph(vertices, edges)
        
        assert g.check_regular_graph() is True
