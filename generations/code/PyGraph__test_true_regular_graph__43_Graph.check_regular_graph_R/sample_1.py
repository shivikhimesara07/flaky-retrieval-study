import pytest
from py_graph_t.Graph import Graph
from py_graph_t.vertex.SimpleVertex import SimpleVertex
from py_graph_t.edges.SimpleEdge import SimpleEdge

# Helper function to manually set up a graph state for testing
def setup_graph(vertices_map, edges_list):
    g = Graph()
    g.vertices = vertices_map
    g.edges = edges_list
    return g

class TestGraphRegularity:

    def test_regular_cycle_c4(self):
        """
        Test case where all vertices have degree 2 (C4 cycle).
        Should return True.
        """
        # Vertices: a, b, c, d
        v_map = {'a': 1, 'b': 1, 'c': 1, 'd': 1}
        
        # Edges: (a, b), (b, c), (c, d), (d, a)
        e_list = [
            SimpleEdge('a', 'b'),
            SimpleEdge('b', 'c'),
            SimpleEdge('c', 'd'),
            SimpleEdge('d', 'a')
        ]
        
        g = setup_graph(v_map, e_list)
        
        # Expected degrees: 2, 2, 2, 2
        assert g.check_regular_graph() is True

    def test_regular_complete_k4(self):
        """
        Test case where all vertices have degree 3 (K4 complete graph).
        Should return True.
        """
        v_map = {'a': 1, 'b': 1, 'c': 1, 'd': 1}
        
        # All 6 edges in K4
        e_list = [
            SimpleEdge('a', 'b'), SimpleEdge('a', 'c'), SimpleEdge('a', 'd'),
            SimpleEdge('b', 'c'), SimpleEdge('b', 'd'), SimpleEdge('c', 'd')
        ]
        
        g = setup_graph(v_map, e_list)
        
        # Expected degrees: 3, 3, 3, 3
        assert g.check_regular_graph() is True

    def test_non_regular_path_p3(self):
        """
        Test case (Path graph P3). Degrees are 1, 2, 1.
        Should return False.
        """
        # Vertices: a, b, c
        v_map = {'a': 1, 'b': 1, 'c': 1}
        
        # Edges: (a, b), (b, c)
        e_list = [
            SimpleEdge('a', 'b'),
            SimpleEdge('b', 'c')
        ]
        
        g = setup_graph(v_map, e_list)
        
        # Expected degrees: 1, 2, 1
        assert g.check_regular_graph() is False

    def test_single_vertex_graph(self):
        """
        Test case with one vertex and no edges.
        Valency is [0]. Should return True (conventionally regular).
        """
        v_map = {'a': 1}
        e_list = []
        g = setup_graph(v_map, e_list)
        
        assert g.check_regular_graph() is True

    def test_empty_graph(self):
        """
        Test case with zero vertices and zero edges.
        Valency list is empty. Should return True.
        """
        v_map = {}
        e_list = []
        g = setup_graph(v_map, e_list)
        
        assert g.check_regular_graph() is True

    def test_non_regular_with_loop(self):
        """
        Test case where one vertex has a loop, causing differing degrees.
        (a, b) + (a, a) -> Degrees are 3, 1.
        Should return False.
        """
        # Vertices: a, b
        v_map = {'a': 1, 'b': 1}
        
        # Edges: (a, b) (degree 1 for both) and (a, a) (adds 2 to 'a' degree)
        e_list = [
            SimpleEdge('a', 'b'),
            SimpleEdge('a', 'a')
        ]
        
        g = setup_graph(v_map, e_list)
        
        # Degrees: a=3, b=1
        assert g.check_regular_graph() is False

    def test_regular_multiple_edges(self):
        """
        Test case where multiple edges exist between two nodes, but all vertices 
        maintain the same degree.
        (a, b) x 3. Degrees: 3, 3.
        """
        v_map = {'a': 1, 'b': 1}
        
        e_list = [
            SimpleEdge('a', 'b'),
            SimpleEdge('a', 'b'),
            SimpleEdge('a', 'b')
        ]
        
        g = setup_graph(v_map, e_list)
        
        # Degrees: 3, 3
        assert g.check_regular_graph() is True
