import pytest
from py_graph_t.Graph import Graph
# Assuming VertexNotExistsException is available in the same module or a related exceptions module
# Based on the provided structure, we'll assume it's available for import.
from py_graph_t.exceptions import VertexNotExistsException 


class TestGraphDeleteVertex:
    """
    Unit tests for Graph.delete_vertex method.
    """

    def setup_method(self):
        """Set up a fresh graph instance before each test."""
        self.graph = Graph()

    # --- Success Scenarios ---

    def test_delete_vertex_no_edges(self):
        """Test deleting a vertex that has no associated edges."""
        vertex_id = "A"
        self.graph.vertices[vertex_id] = {"name": "Vertex A"} # Simulate vertex existence
        
        # Mock vertex_exists and num_vertex for internal consistency
        self.graph.vertex_exists = lambda v: v in self.graph.vertices
        self.graph.num_vertex = lambda: len(self.graph.vertices)
        
        # Mock the return value structure
        vertex_data = {"name": "Vertex A"}
        self.graph.vertices[vertex_id] = vertex_data
        self.graph.vertices.__delitem__ = lambda k: self.graph.vertices.pop(k, None)

        # Execute the method
        vertex_removed = self.graph.delete_vertex(vertex_id)
        
        # Assertions
        assert self.graph.vertex_exists(vertex_id) is False
        assert self.graph.num_vertex() == 0
        assert vertex_removed == vertex_data

    def test_delete_vertex_with_multiple_edges(self):
        """Test deleting a vertex connected to several edges."""
        V1 = "A"
        V2 = "B"
        V3 = "C"
        
        # Setup initial state
        self.graph.vertices[V1] = {"name": "A"}
        self.graph.vertices[V2] = {"name": "B"}
        self.graph.vertices[V3] = {"name": "C"}
        
        # Setup edges: A-B, A-C, B-C
        self.graph.edges = [
            {"u": V1, "v": V2, "id": "e1"}, # Edge 0: A-B
            {"u": V1, "v": V3, "id": "e2"}, # Edge 1: A-C
            {"u": V2, "v": V3, "id": "e3"}  # Edge 2: B-C
        ]
        
        # Mock helpers
        self.graph.vertex_exists = lambda v: v in self.graph.vertices
        self.graph.is_terminal = lambda edge, value: value in (edge['u'], edge['v'])
        self.graph.num_vertex = lambda: len(self.graph.vertices)
        self.graph.vertices.__delitem__ = lambda k: self.graph.vertices.pop(k, None)

        # Execute the method (deleting A)
        vertex_removed = self.graph.delete_vertex(V1)
        
        # Assertions
        assert self.graph.vertex_exists(V1) is False
        assert self.graph.num_vertex() == 2 # B and C remain
        
        # Should remove e1 (A-B) and e2 (A-C)
        assert len(self.graph.edges) == 1
        assert self.graph.edges[0]['id'] == "e3" # Only B-C remains
        
        assert vertex_removed == {"name": "A"}


    def test_delete_vertex_single_edge_removal(self):
        """Test deleting a vertex connected to exactly one edge."""
        V1 = "X"
        V2 = "Y"
        
        # Setup initial state
        self.graph.vertices[V1] = {"name": "X"}
        self.graph.vertices[V2] = {"name": "Y"}
        
        # Setup edges: X-Y
        self.graph.edges = [
            {"u": V1, "v": V2, "id": "e1"} 
        ]
        
        # Mock helpers
        self.graph.vertex_exists = lambda v: v in self.graph.vertices
        self.graph.is_terminal = lambda edge, value: value in (edge['u'], edge['v'])
        self.graph.num_vertex = lambda: len(self.graph.vertices)
        self.graph.vertices.__delitem__ = lambda k: self.graph.vertices.pop(k, None)

        # Execute the method (deleting X)
        vertex_removed = self.graph.delete_vertex(V1)
        
        # Assertions
        assert self.graph.vertex_exists(V1) is False
        assert self.graph.num_vertex() == 1 # Y remains
        assert len(self.graph.edges) == 0 # Edge was removed
        assert vertex_removed == {"name": "X"}

    # --- Failure Scenarios ---

    def test_delete_vertex_nonexistent(self):
        """Test deleting a vertex that does not exist and ensures the exception is raised."""
        non_existent_id = "Z"

        # Mock helper to simulate vertex existence failure
        self.graph.vertex_exists = lambda v: v not in self.graph.vertices
        
        # Ensure graph state is clean
        self.graph.vertices = {} 
        self.graph.edges = []

        # Assert that calling the method raises the specific exception
        with pytest.raises(VertexNotExistsException):
            self.graph.delete_vertex(non_existent_id)

    def test_delete_vertex_nonexistent_with_edges_present(self):
        """
        Test deleting a non-existent vertex even if edges exist, 
        to ensure no crash occurs and the correct exception is raised.
        """
        non_existent_id = "Z"
        
        # Setup existing edges in the graph
        self.graph.edges = [{"u": "A", "v": "B", "id": "e1"}]
        
        # Mock helper to simulate vertex existence failure
        self.graph.vertex_exists = lambda v: v not in self.graph.vertices
        
        with pytest.raises(VertexNotExistsException):
            self.graph.delete_vertex(non_existent_id)
            
        # Ensure the graph state (edges) was not modified
        assert len(self.graph.edges) == 1
