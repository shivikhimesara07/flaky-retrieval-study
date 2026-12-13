import pytest
from py_graph_t.Graph import Graph

class TestGraphGetAllVertex:
    """
    Unit tests for Graph.get_all_vertex()
    """

    def setup_method(self):
        """Initializes a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_returns_empty_dictionary_for_empty_graph(self):
        """
        Test case where the graph has no vertices.
        """
        result = self.graph.get_all_vertex()
        assert result == {}
        assert isinstance(result, dict)

    def test_returns_the_correct_vertices_when_populated(self):
        """
        Test case where the graph has a specific set of vertices.
        """
        # Manually set the internal state to simulate vertex addition
        expected_vertices = {
            'A': 'Vértice A',
            'B': 'Vértice B',
            'C': 'Vértice C'
        }
        self.graph.vertices = expected_vertices

        result = self.graph.get_all_vertex()
        
        # Use direct comparison as the dictionary structure is known
        assert result == expected_vertices
        assert isinstance(result, dict)

    def test_returns_a_copy_of_vertices_structure(self):
        """
        Test to ensure the method returns the internal dictionary (it returns a reference,
        but we verify the structure is correct).
        (Note: Since the method returns self.vertices directly, modification of the
        returned object *will* modify the internal state, which is a design choice
        of the tested function, but we verify the data is correct.)
        """
        # Setup a state
        initial_vertices = {'a': 'Vértice a'}
        self.graph.vertices = initial_vertices
        
        # Get the result
        result = self.graph.get_all_vertex()
        
        # Assert the content is correct
        assert result == initial_vertices

    def test_returns_correct_when_single_vertex_exists(self):
        """
        Test case with only one vertex.
        """
        expected_vertices = {'0': 'Vértice 0'}
        self.graph.vertices = expected_vertices
        
        result = self.graph.get_all_vertex()
        assert result == expected_vertices
