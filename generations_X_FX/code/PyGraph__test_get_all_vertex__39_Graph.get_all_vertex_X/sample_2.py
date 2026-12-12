import pytest
from py_graph_t.Graph import Graph

class TestGraphGetAllVertex:
    """Tests for Graph.get_all_vertex()"""

    def setup_method(self):
        """Set up a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_get_all_vertex_empty_graph(self):
        """
        Test that get_all_vertex returns an empty dictionary when no vertices are added.
        """
        expected = {}
        actual = self.graph.get_all_vertex()
        assert actual == expected

    def test_get_all_vertex_with_vertices(self):
        """
        Test that get_all_vertex returns the dictionary containing all added vertices.
        We simulate adding vertices by directly manipulating the internal state
        to match the expected structure from the project examples.
        """
        # Simulate adding vertices and assigning them complex values
        self.graph.vertices = {
            "a": "Vértice a",
            "b": "Vértice b",
            "0": "Vértice 0",
            "1": "Vértice 1",
            "2": "Vértice 2",
            "3": "Vértice 3",
            "4": "Vértice 4",
            "5": "Vértice 5",
            "6": "Vértice 6",
            "7": "Vértice 7",
            "8": "Vértice 8",
            "9": "Vértice 9"
        }

        expected = {
            "a": "Vértice a",
            "b": "Vértice b",
            "0": "Vértice 0",
            "1": "Vértice 1",
            "2": "Vértice 2",
            "3": "Vértice 3",
            "4": "Vértice 4",
            "5": "Vértice 5",
            "6": "Vértice 6",
            "7": "Vértice 7",
            "8": "Vértice 8",
            "9": "Vértice 9"
        }

        actual = self.graph.get_all_vertex()
        assert actual == expected

    def test_get_all_vertex_with_single_vertex(self):
        """
        Test retrieving a list containing only one vertex.
        """
        self.graph.vertices = {"solo": "Vertex Solo"}
        expected = {"solo": "Vertex Solo"}
        assert self.graph.get_all_vertex() == expected
