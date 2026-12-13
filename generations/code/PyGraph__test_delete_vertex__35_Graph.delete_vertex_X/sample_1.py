import pytest
from py_graph_t.Graph import Graph
from py_graph_t.exceptions import VertexNotExistsException

class TestGraphDeleteVertex:
    """
    Tests for the Graph.delete_vertex method.
    """

    def setup_method(self):
        # Initialize a standard graph for testing
        self.graph = Graph()
        # Setup vertices
        self.graph.add_vertex("A")
        self.graph.add_vertex("B")
        self.graph.add_vertex("C")
        self.graph.add_vertex("D")

        # Setup edges:
        # A -- B (Edge 1)
        self.graph.add_edge("A", "B", "AB")
        # A -- C (Edge 2)
        self.graph.add_edge("A", "C", "AC")
        # B -- D (Edge 3)
        self.graph.add_edge("B", "D", "BD")
        # C -- D (Edge 4)
        self.graph.add_edge("C", "D", "CD")
        # A has 2 edges
        # B has 2 edges
        # C has 2 edges
        # D has 2 edges

    def test_delete_vertex_with_incident_edges(self):
        """
        Test deleting a vertex (A) that has multiple incident edges.
        Edges (A, B) and (A, C) should be removed.
        """
        initial_vertex_count = len(self.graph.vertices)
        initial_edge_count = len(self.graph.edges)

        vertex_to_delete = "A"
        
        # Execute
        removed_data = self.graph.delete_vertex(vertex_to_delete)

        # Assertions
        # 1. Vertex count should decrease by 1
        assert len(self.graph.vertices) == initial_vertex_count - 1
        # 2. Edge count should decrease by 2 (AB and AC)
        assert len(self.graph.edges) == initial_edge_count - 2
        # 3. The vertex should no longer exist
        assert vertex_to_delete not in self.graph.vertices
        # 4. Check the return value
        assert removed_data == self.graph.vertices[vertex_to_delete] # Note: The original implementation returns the internal dictionary value

    def test_delete_vertex_with_no_incident_edges(self):
        """
        Test deleting a vertex (D) that has only incident edges remaining
        (In this setup, D still has edges, let's try deleting an isolated one first).
        We need to ensure a setup where a vertex is isolated.
        """
        # Create an isolated vertex E
        self.graph.add_vertex("E")
        initial_vertex_count = len(self.graph.vertices)
        initial_edge_count = len(self.graph.edges)

        vertex_to_delete = "E"

        # Execute
        removed_data = self.graph.delete_vertex(vertex_to_delete)

        # Assertions
        # 1. Vertex count should decrease by 1
        assert len(self.graph.vertices) == initial_vertex_count - 1
        # 2. Edge count should remain the same (no edges incident to E)
        assert len(self.graph.edges) == initial_edge_count
        # 3. The vertex should no longer exist
        assert vertex_to_delete not in self.graph.vertices
        # 4. Check the return value
        assert removed_data == self.graph.vertices[vertex_to_delete]

    def test_delete_vertex_removes_all_incident_edges(self):
        """
        Test deleting a vertex (B) whose removal should cascade and remove
        all connected edges (AB, BD).
        """
        initial_edge_count = len(self.graph.edges)
        
        # Execute
        self.graph.delete_vertex("B")

        # Assertions
        # B is removed
        assert "B" not in self.graph.vertices
        
        # Edges removed: AB (Edge 1), BD (Edge 3) -> 2 edges removed
        assert len(self.graph.edges) == initial_edge_count - 2

    def test_delete_vertex_non_existent(self):
        """
        Test that attempting to delete a vertex that does not exist raises VertexNotExistsException.
        """
        with pytest.raises(VertexNotExistsException):
            self.graph.delete_vertex("Z")

    def test_delete_last_vertex(self):
        """
        Test deleting the very last vertex in the graph.
        """
        # Start with a clean graph
        clean_graph = Graph()
        clean_graph.add_vertex("Z")
        
        # Execute
        clean_graph.delete_vertex("Z")
        
        # Assertions
        assert len(clean_graph.vertices) == 0
        assert len(clean_graph.edges) == 0
        assert "Z" not in clean_graph.vertices
