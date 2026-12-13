import pytest
from py_graph_t.Graph import Graph
from py_graph_t.SimpleVertex import SimpleVertex # Required for internal comparison in the method

class TestGraphCheckRegularGraph:

    def test_empty_graph_is_regular(self):
        """Test case where the graph has no vertices or edges."""
        graph = Graph()
        # Since self.vertices is empty, valency will be [], set([]) has length 0. 0 <= 1 is True.
        assert graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self):
        """Test case with only one vertex (degree 0)."""
        graph = Graph()
        graph.vertices["a"] = SimpleVertex("a")
        # No edges, valency = [0]. len(set([0])) = 1.
        assert graph.check_regular_graph() is True

    def test_regular_graph_complete_k3(self):
        """Test a complete graph with 3 vertices (K3, degree 2)."""
        graph = Graph()
        
        # Setup vertices
        graph.vertices["a"] = SimpleVertex("a")
        graph.vertices["b"] = SimpleVertex("b")
        graph.vertices["c"] = SimpleVertex("c")

        # Setup edges: (a, b), (b, c), (c, a)
        # Note: The implementation relies on SimpleVertex comparison for edges.
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("a"), 'vertex_b': SimpleVertex("b")}))
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("b"), 'vertex_b': SimpleVertex("c")}))
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("c"), 'vertex_b': SimpleVertex("a")}))
        
        # All vertices should have degree 2
        assert graph.check_regular_graph() is True

    def test_regular_graph_empty_edges(self):
        """Test a graph with multiple vertices but no edges (degree 0)."""
        graph = Graph()
        graph.vertices["a"] = SimpleVertex("a")
        graph.vertices["b"] = SimpleVertex("b")
        graph.vertices["c"] = SimpleVertex("c")
        
        # Edges list is empty, all degrees are 0.
        assert graph.check_regular_graph() is True

    def test_not_regular_graph_path_graph_p4(self):
        """Test a path graph P4 (degrees: 1, 2, 2, 1). Not regular."""
        graph = Graph()
        
        # Setup vertices
        graph.vertices["a"] = SimpleVertex("a")
        graph.vertices["b"] = SimpleVertex("b")
        graph.vertices["c"] = SimpleVertex("c")
        graph.vertices["d"] = SimpleVertex("d")

        # Setup edges: (a, b), (b, c), (c, d)
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("a"), 'vertex_b': SimpleVertex("b")}))
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("b"), 'vertex_b': SimpleVertex("c")}))
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("c"), 'vertex_b': SimpleVertex("d")}))

        # Degrees: a=1, b=2, c=2, d=1. Not all equal.
        assert graph.check_regular_graph() is False

    def test_not_regular_graph_star_graph(self):
        """Test a star graph (one center, multiple leaves). Not regular."""
        graph = Graph()
        
        # Setup vertices
        graph.vertices["center"] = SimpleVertex("center")
        graph.vertices["leaf1"] = SimpleVertex("leaf1")
        graph.vertices["leaf2"] = SimpleVertex("leaf2")

        # Setup edges: (center, leaf1), (center, leaf2)
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("center"), 'vertex_b': SimpleVertex("leaf1")}))
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("center"), 'vertex_b': SimpleVertex("leaf2")}))

        # Degrees: center=2, leaf1=1, leaf2=1. Not all equal.
        assert graph.check_regular_graph() is False

    def test_regular_graph_cycle_c4(self):
        """Test a cycle graph with 4 vertices (C4, degree 2)."""
        graph = Graph()
        
        # Setup vertices
        graph.vertices["a"] = SimpleVertex("a")
        graph.vertices["b"] = SimpleVertex("b")
        graph.vertices["c"] = SimpleVertex("c")
        graph.vertices["d"] = SimpleVertex("d")

        # Setup edges: (a, b), (b, c), (c, d), (d, a)
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("a"), 'vertex_b': SimpleVertex("b")}))
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("b"), 'vertex_b': SimpleVertex("c")}))
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("c"), 'vertex_b': SimpleVertex("d")}))
        graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex("d"), 'vertex_b': SimpleVertex("a")}))
        
        # All vertices should have degree 2
        assert graph.check_regular_graph() is True
