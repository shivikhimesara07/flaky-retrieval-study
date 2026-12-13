import pytest
from py_graph_t.Graph import Graph

class TestGraphGetAllVertex:
    """
    Tests for Graph.get_all_vertex()
    """

    def setup_method(self):
        # Initialize a fresh Graph instance before every test
        self.graph = Graph()

    def test_get_all_vertex_empty(self):
        """
        Test case where the graph has no vertices.
        """
        # Assert that the returned dictionary is empty
        assert self.graph.get_all_vertex() == {}

    def test_get_all_vertex_with_single_vertex(self):
        """
        Test case with one vertex added.
        """
        # Assuming add_vertex accepts a label and creates a vertex object
        self.graph.vertices = {"A": "Vértice A"}
        # We directly set self.vertices to simulate successful vertex addition
        expected_dict = {"A": "Vértice A"}
        assert self.graph.get_all_vertex() == expected_dict

    def test_get_all_vertex_with_multiple_vertices(self):
        """
        Test case with multiple vertices added.
        """
        # Manually populate self.vertices to simulate a populated graph
        self.graph.vertices = {
            "start": "Vértice start",
            "middle": "Vértice middle",
            "end": "Vértice end"
        }
        expected_dict = {
            "start": "Vértice start",
            "middle": "Vértice middle",
            "end": "Vértice end"
        }
        
        # Test equality against the expected dictionary
        result = self.graph.get_all_vertex()
        assert result == expected_dict

        # Also test the specific string representation style used in the provided example
        # This verifies the internal structure matches the expected string output
        expected_string = "{'start': 'Vértice start', 'middle': 'Vértice middle', 'end': 'Vértice end'}"
        assert str(result) == expected_string
