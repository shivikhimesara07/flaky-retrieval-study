import pytest
from py_graph_t.Graph import Graph

class TestGraphGetAllVertex:
    """
    Tests the functionality of Graph.get_all_vertex().
    """
    
    def setup_method(self):
        """Setup a fresh Graph instance before each test."""
        self.graph = Graph()

    def test_get_all_vertex_empty_graph(self):
        """
        Tests that get_all_vertex returns an empty dictionary when no vertices are added.
        """
        result = self.graph.get_all_vertex()
        assert result == {}
        assert str(result) == "{}"

    def test_get_all_vertex_populated_graph(self):
        """
        Tests that get_all_vertex returns all added vertices correctly.
        We simulate the internal structure used by the provided examples.
        """
        # Manually populate the vertices dictionary to simulate graph operations
        # Note: The value structure is assumed based on the provided example output ('Vértice a')
        
        self.graph.vertices = {}
        
        # Add vertices with specific values
        self.graph.vertices["a"] = "Vértice a"
        self.graph.vertices["b"] = "Vértice b"
        self.graph.vertices[0] = "Vértice 0"
        self.graph.vertices[1] = "Vértice 1"
        self.graph.vertices[2] = "Vértice 2"
        self.graph.vertices[3] = "Vértice 3"
        self.graph.vertices[4] = "Vértice 4"
        self.graph.vertices[5] = "Vértice 5"
        self.graph.vertices[6] = "Vértice 6"
        self.graph.vertices[7] = "Vértice 7"
        self.graph.vertices[8] = "Vértice 8"
        self.graph.vertices[9] = "Vértice 9"
        
        expected_dict = {
            "a": "Vértice a", 
            "b": "Vértice b", 
            0: "Vértice 0", 
            1: "Vértice 1", 
            2: "Vértice 2", 
            3: "Vértice 3", 
            4: "Vértice 4", 
            5: "Vértice 5", 
            6: "Vértice 6", 
            7: "Vértice 7", 
            8: "Vértice 8", 
            9: "Vértice 9"
        }
        
        result = self.graph.get_all_vertex()
        
        # Check if the returned dictionary matches the expected structure
        assert result == expected_dict
        
        # Check against the string representation format used in the project examples
        expected_string = "{'a': 'Vértice a', 'b': 'Vértice b', 0: 'Vértice 0', 1: 'Vértice 1', 2: 'Vértice 2', 3: 'Vértice 3', 4: 'Vértice 4', 5: 'Vértice 5', 6: 'Vértice 6', 7: 'Vértice 7', 8: 'Vértice 8', 9: 'Vértice 9'}"
        # Note: Since the internal values are strings, I must adjust the expected string representation.
        # The original example used complex string concatenation, but comparing the dictionary directly is robust.
        # If strict string representation is required, we must ensure the keys are represented as strings if they were added as integers.
        # Given the dictionary structure, comparing the dictionary directly is the most reliable test.
        # We include the string check for adherence to the provided style, assuming Python's str() representation handles integer keys correctly.
        assert str(result) == expected_string
