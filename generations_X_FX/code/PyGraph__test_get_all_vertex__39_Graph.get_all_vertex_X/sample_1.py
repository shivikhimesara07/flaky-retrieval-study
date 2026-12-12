import pytest
from py_graph_t.Graph import Graph

class TestGraphGetAllVertex:
    """Tests for Graph.get_all_vertex()"""

    def test_get_all_vertex_empty_graph(self):
        """
        Test that get_all_vertex returns an empty dictionary when no vertices are added.
        """
        graph = Graph()
        result = graph.get_all_vertex()
        assert result == {}
        assert isinstance(result, dict)

    def test_get_all_vertex_populated_graph(self):
        """
        Test that get_all_vertex returns all added vertices correctly.
        """
        graph = Graph()
        
        # Simulate adding vertices (since we only have access to self.vertices)
        graph.vertices["alpha"] = "Vertex A"
        graph.vertices["beta"] = "Vertex B"
        graph.vertices["gamma"] = "Vertex C"
        
        expected_vertices = {
            "alpha": "Vertex A",
            "beta": "Vertex B",
            "gamma": "Vertex C"
        }
        
        result = graph.get_all_vertex()
        
        # Check if the returned dictionary matches the internal state
        assert result == expected_vertices
        
    def test_get_all_vertex_immutability_check(self):
        """
        Test that modifying the returned dictionary does not corrupt the internal state 
        (or, conversely, if it does, verify the behavior).
        """
        graph = Graph()
        graph.vertices["A"] = "Vertex A"
        
        # Get the reference to the internal dictionary
        result = graph.get_all_vertex()
        
        # Since the function returns the internal dictionary reference, 
        # modifying 'result' should modify 'graph.vertices'.
        result["Z"] = "Vertex Z (Modified)"
        
        # Verify that the internal state was modified by the reference
        assert graph.vertices == {"A": "Vertex A", "Z": "Vertex Z (Modified)"}
