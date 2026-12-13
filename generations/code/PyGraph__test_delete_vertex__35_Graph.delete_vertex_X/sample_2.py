import pytest
from py_graph_t.Graph import Graph
# Assuming VertexNotExistsException is available in the project's exception module
from py_graph_t.exceptions import VertexNotExistsException 

class TestGraphDeleteVertex:
    
    def setup_method(self):
        """Setup a complex graph for testing deletion."""
        self.graph = Graph()
        
        # Setup vertices
        self.graph.add_vertex("A", metadata={"type": "node_a"})
        self.graph.add_vertex("B", metadata={"type": "node_b"})
        self.graph.add_vertex("C", metadata={"type": "node_c"})
        self.graph.add_vertex("D", metadata={"type": "node_d"})
        
        # Setup edges (A -> B, A -> C, B -> C, C -> D)
        self.graph.add_edge("A", "B", weight=1)
        self.graph.add_edge("A", "C", weight=2)
        self.graph.add_edge("B", "C", weight=3)
        self.graph.add_edge("C", "D", weight=4)

    def test_delete_vertex_non_existent(self):
        """Test deleting a vertex that does not exist."""
        with pytest.raises(VertexNotExistsException):
            self.graph.delete_vertex("Z")

    def test_delete_isolated_vertex(self):
        """Test deleting a vertex that has no connections."""
        self.graph.add_vertex("E") # Isolated vertex
        
        # Check initial state
        assert self.graph.num_vertex() == 5
        assert len(self.graph.edges) == 4
        
        # Perform deletion
        deleted_vertex = self.graph.delete_vertex("E")
        
        # Assertions
        assert self.graph.num_vertex() == 4
        assert len(self.graph.edges) == 4  # No edges removed
        assert deleted_vertex == self.graph.vertices["E"]

    def test_delete_vertex_with_multiple_connections(self):
        """Test deleting a central vertex (A) and ensuring all incident edges are removed."""
        
        # Initial state check
        initial_num_edges = len(self.graph.edges) # Should be 4
        
        # Perform deletion of 'A' (connected to B and C)
        deleted_vertex = self.graph.delete_vertex("A")
        
        # Assertions
        
        # 1. Vertex should be removed
        assert self.graph.num_vertex() == 3 # A, B, C, D -> B, C, D
        assert "A" not in self.graph.vertices
        
        # 2. Incident edges (A-B, A-C) should be removed. 
        # Remaining edges: B-C, C-D (2 edges)
        assert len(self.graph.edges) == 2
        
        # 3. Returned value should be correct
        assert deleted_vertex == self.graph.vertices["A"]
        
        # 4. Remaining vertices should still exist
        assert "B" in self.graph.vertices
        assert "D" in self.graph.vertices

    def test_delete_last_vertex(self):
        """Test deleting the last remaining vertex in the graph."""
        
        # Setup a minimal graph (A-B)
        minimal_graph = Graph()
        minimal_graph.add_vertex("X", metadata={})
        minimal_graph.add_vertex("Y", metadata={})
        minimal_graph.add_edge("X", "Y", weight=1)
        
        # Delete X
        deleted_x = minimal_graph.delete_vertex("X")
        
        # Assertions after deleting X
        assert minimal_graph.num_vertex() == 1
        assert minimal_graph.edges == []
        assert "X" not in minimal_graph.vertices
        assert deleted_x == minimal_graph.vertices["X"]
        
        # Delete Y
        deleted_y = minimal_graph.delete_vertex("Y")
        
        # Assertions after deleting Y
        assert minimal_graph.num_vertex() == 0
        assert len(minimal_graph.edges) == 0
        assert "Y" not in minimal_graph.vertices
        assert deleted_y == minimal_graph.vertices["Y"]

    def test_delete_vertex_from_empty_graph(self):
        """Test deleting a vertex when the graph is empty (should raise exception)."""
        empty_graph = Graph()
        with pytest.raises(VertexNotExistsException):
            empty_graph.delete_vertex("A")
