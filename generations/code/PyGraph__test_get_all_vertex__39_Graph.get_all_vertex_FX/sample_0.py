import pytest
from py_graph_t.Graph import Graph

class TestGraphGetAllVertex:
    """
    Tests for Graph.get_all_vertex.
    """

    def setup_method(self):
        """
        Set up a fresh Graph instance for each test.
        """
        self.graph = Graph()
        # Assume add_vertex exists and populates self.vertices correctly
        # (e.g., calling add_vertex("a") results in self.vertices["a"] being set to Vértice a)

    def test_get_all_vertex_empty_graph(self):
        """
        Tests that get_all_vertex returns an empty dictionary when no vertices are added.
        """
        vertices = self.graph.get_all_vertex()
        assert isinstance(vertices, dict)
        assert vertices == {}

    def test_get_all_vertex_with_vertices(self):
        """
        Tests that get_all_vertex returns all added vertices in the dictionary format.
        """
        # Add some vertices
        self.graph.add_vertex("a")
        self.graph.add_vertex("b")
        self.graph.add_vertex("1")
        self.graph.add_vertex("2")

        # Expected output based on the existing project style
        expected_dict = {
            'a': 'Vértice a',
            'b': 'Vértice b',
            '1': 'Vértice 1',
            '2': 'Vértice 2'
        }

        vertices = self.graph.get_all_vertex()
        
        # Note: Since the original example uses str() comparison, 
        # we rely on the dict representation being consistent.
        assert str(vertices) == str(expected_dict)

    def test_get_all_vertex_many_vertices(self):
        """
        Tests retrieval of a larger set of vertices.
        """
        # Add a range of vertices
        for i in range(10):
            self.graph.add_vertex(str(i))
        self.graph.add_vertex("alpha")
        self.graph.add_vertex("beta")
        
        # Expected vertices (Keys are strings, values are vertex object representations)
        expected_dict = {
            '0': 'Vértice 0', '1': 'Vértice 1', '2': 'Vértice 2', '3': 'Vértice 3', '4': 'Vértice 4',
            '5': 'Vértice 5', '6': 'Vértice 6', '7': 'Vértice 7', '8': 'Vértice 8', '9': 'Vértice 9',
            'alpha': 'Vértice alpha', 'beta': 'Vértice beta'
        }

        vertices = self.graph.get_all_vertex()
        assert str(vertices) == str(expected_dict)
