import pytest
from py_graph_t.Graph import Graph

class TestGraph:
    
    # Setup method to initialize and populate the graph for testing
    def setup_method(self):
        self.graph = Graph()
        
        # Define known vertices and their expected representations
        self.vertex_a = "a"
        self.vertex_b = "b"
        
        # Add vertices
        self.graph.vertices = {self.vertex_a: "Vértice a"}
        self.graph.vertices[self.vertex_b] = "Vértice b"

        # Add more vertices
        for x in range(5):
            self.graph.vertices[str(x)] = f"Vértice {x}"

    def test_get_all_vertex_empty_graph(self):
        """Test retrieval of vertices when the graph is empty."""
        empty_graph = Graph()
        # When empty, it should return an empty dictionary
        assert empty_graph.get_all_vertex() == {}
        assert str(empty_graph.get_all_vertex()) == "{}"

    def test_get_all_vertex_populated_graph(self):
        """Test retrieval of all vertices in a populated graph."""
        
        expected_vertices = {
            self.vertex_a: "Vértice a",
            self.vertex_b: "Vértice b",
            "0": "Vértice 0",
            "1": "Vértice 1",
            "2": "Vértice 2",
            "3": "Vértice 3",
            "4": "Vértice 4",
        }
        
        # Test the returned object is the expected dictionary
        returned_vertices = self.graph.get_all_vertex()
        assert returned_vertices == expected_vertices
        
        # Test using the existing project style (string comparison)
        expected_string = "{'a': 'Vértice a', 'b': 'Vértice b', '0': 'Vértice 0', '1': 'Vértice 1', '2': 'Vértice 2', '3': 'Vértice 3', '4': 'Vértice 4'}"
        assert str(returned_vertices) == expected_string
