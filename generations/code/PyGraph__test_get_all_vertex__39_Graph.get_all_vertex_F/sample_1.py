import pytest
from py_graph_t.Graph import Graph

class TestGraphGetAllVertex:
    """
    Unit tests for Graph.get_all_vertex().
    """

    def setup_method(self):
        """Setup a fresh graph instance before each test."""
        self.graph = Graph()

    def test_initial_state_returns_empty_dictionary(self):
        """
        Test that get_all_vertex returns an empty dictionary when the graph is initialized.
        """
        vertices = self.graph.get_all_vertex()
        assert isinstance(vertices, dict)
        assert len(vertices) == 0
        assert vertices == {}

    def test_returns_populated_vertices(self):
        """
        Test that get_all_vertex returns all vertices when the graph has been populated.
        """
        # Simulate adding vertices (since we don't have the add_vertex method)
        self.graph.vertices = {
            'a': 'Vértice a',
            'b': 'Vértice b',
            'c': 'Vértice c'
        }
        
        expected_vertices = {
            'a': 'Vértice a',
            'b': 'Vértice b',
            'c': 'Vértice c'
        }
        
        result = self.graph.get_all_vertex()
        
        # Check type and content
        assert isinstance(result, dict)
        assert result == expected_vertices
        assert len(result) == 3

    def test_returns_correct_representation_when_populated(self):
        """
        Test the string representation of the returned dictionary, similar to the provided example.
        """
        # Simulate adding vertices
        self.graph.vertices = {
            '0': 'Vértice 0',
            '1': 'Vértice 1'
        }

        result = self.graph.get_all_vertex()
        
        # Check the string representation format
        expected_string = "{'0': 'Vértice 0', '1': 'Vértice 1'}"
        assert str(result) == expected_string

    def test_mutability_of_returned_vertices(self):
        """
        Test that modifying the returned dictionary changes the graph's internal state.
        (This tests the side effect of returning a direct reference).
        """
        # Setup
        self.graph.vertices = {'x': 'X', 'y': 'Y'}
        
        # Get the reference
        returned_vertices = self.graph.get_all_vertex()

        # Modify the returned object
        returned_vertices['z'] = 'Z'
        del returned_vertices['x']

        # Check the graph state
        assert len(self.graph.vertices) == 2
        assert 'z' in self.graph.vertices
        assert 'x' not in self.graph.vertices
