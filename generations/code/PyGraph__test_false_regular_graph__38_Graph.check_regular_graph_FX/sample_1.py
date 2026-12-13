import pytest
from py_graph_t.Graph import Graph

class TestGraphCheckRegularGraph:
    """
    Tests for Graph.check_regular_graph method.
    """

    @pytest.fixture
    def empty_graph(self):
        """Fixture for a graph with no vertices or edges."""
        g = Graph()
        return g

    def test_empty_graph_is_regular(self, empty_graph):
        """A graph with no vertices is trivially regular (all degrees 0)."""
        assert empty_graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self):
        """A graph with one vertex and no edges is regular (degree 0)."""
        g = Graph()
        g.vertices['a'] = None # Assuming internal vertex structure initialization
        assert g.check_regular_graph() is True

    def test_regular_cycle_c3(self):
        """Test a regular graph (Triangle/C3, all vertices degree 2)."""
        g = Graph()
        g.vertices['a'] = None
        g.vertices['b'] = None
        g.vertices['c'] = None
        
        # Assuming add_edge exists and correctly populates self.edges
        # We simulate adding edges for clarity, assuming the method handles edge structure
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'c', 'vertex_b': 'a'}))

        assert g.check_regular_graph() is True

    def test_regular_complete_k4(self):
        """Test a regular graph (K4, all vertices degree 3)."""
        g = Graph()
        g.vertices['a'] = None
        g.vertices['b'] = None
        g.vertices['c'] = None
        g.vertices['d'] = None

        # K4 has 6 edges: ab, ac, ad, bc, bd, cd
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'c'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'd'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'd'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'c', 'vertex_b': 'd'}))

        assert g.check_regular_graph() is True

    def test_non_regular_path_p3(self):
        """Test a non-regular graph (Path P3: degrees 1, 2, 1)."""
        g = Graph()
        g.vertices['a'] = None
        g.vertices['b'] = None
        g.vertices['c'] = None

        # Edges: a-b, b-c
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'}))
        g.edges.append(type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'}))

        assert g.check_regular_graph() is False

    def test_non_regular_uneven_degrees(self):
        """Test a graph where degrees are mixed (e.g., 1, 2)."""
        g = Graph()
        g.vertices['a'] = None
        g.vertices['b'] = None
        g.vertices['c'] = None

        # Edges: a-b, b-c, a-c (C3) + adding a second edge to b (e.g., b-d, but we only use a, b, c)
        # Let's make a simple uneven case: a-b (deg 1, 1), b-c (deg 2, 1), a-c (deg 2, 2)
        
        # Edge 1: a-b
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'}))
        # Edge 2: b-c
        g.edges.append(type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'c'}))
        # Edge 3: a-c
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'c'}))
        
        # Degrees: a=2, b=2, c=2. Wait, this is regular. Let's adjust.
        
        # New setup: K3 (a, b, c) - 3 edges. This is regular (2, 2, 2).
        # Let's add an isolated vertex 'd'.
        g.vertices['d'] = None 
        # Degrees: a=2, b=2, c=2, d=0.
        
        assert g.check_regular_graph() is False

    def test_graph_with_loops_and_self_edges(self):
        """
        Check behavior when self-loops are present. 
        (Assuming the implementation counts a loop as contributing 2 to the degree).
        
        NOTE: The provided implementation iterates over edges and checks if the vertex matches A or B.
        If an edge is (v, v), it will match both A and B checks, thus contributing 2.
        """
        g = Graph()
        g.vertices['a'] = None
        g.vertices['b'] = None

        # Edge 1: a-b (Degree 1, 1)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'}))
        # Edge 2: self-loop on 'a' (Degree +2 for 'a')
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'a'}))
        # Edge 3: self-loop on 'b' (Degree +2 for 'b')
        g.edges.append(type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'b'}))

        # Expected degrees: a = 1 + 2 = 3, b = 1 + 2 = 3. This should be regular.
        assert g.check_regular_graph() is True

    def test_graph_with_loops_and_non_regularity(self):
        """Test a graph where loops cause uneven distribution."""
        g = Graph()
        g.vertices['a'] = None
        g.vertices['b'] = None

        # Edge 1: a-b (Degree 1, 1)
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'b'}))
        # Edge 2: self-loop on 'a' (Degree +2 for 'a')
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'a'}))
        # Edge 3: self-loop on 'b' (Degree +2 for 'b')
        g.edges.append(type('Edge', (object,), {'vertex_a': 'b', 'vertex_b': 'b'}))
        # Edge 4: self-loop on 'a' (Degree +2 for 'a')
        g.edges.append(type('Edge', (object,), {'vertex_a': 'a', 'vertex_b': 'a'}))

        # Expected degrees: a = 1 + 2 + 2 = 5, b = 1 + 2 = 3. Not regular.
        assert g.check_regular_graph() is False
