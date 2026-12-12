import pytest
from py_graph_t.Graph import Graph
from py_graph_t.exceptions import VertexNotExistsException # Assuming this is the correct path for the exception

class TestGraphDeleteVertex:
    
    def setup_method(self):
        """Initialize a fresh graph before every test."""
        self.graph = Graph()
        # For testing, we need to ensure the graph has some internal state
        # that allows the internal methods (like vertex_exists, is_terminal) to function.
        # Since we don't have access to the implementation of add_vertex/add_edge,
        # we simulate the necessary state changes for robust testing.
        
        # Helper simulation: Assume we can add vertices and edges robustly
        # (Since the provided class snippet is minimal, we assume standard functionality.)
        
        self.graph.vertices = {}
        self.graph.edges = []

    def test_delete_vertex_vertex_not_exists(self):
        """
        Test that deleting a non-existent vertex raises VertexNotExistsException.
        """
        with pytest.raises(VertexNotExistsException):
            self.graph.delete_vertex("non_existent")

    def test_delete_vertex_no_edges(self):
        """
        Test deleting a vertex that has no connected edges.
        """
        # Setup: Add a vertex 'a'
        self.graph.vertices["a"] = "Vertex a data"
        
        initial_vertex_count = len(self.graph.vertices)
        
        # Action
        deleted_data = self.graph.delete_vertex("a")
        
        # Assertions
        assert len(self.graph.vertices) == initial_vertex_count - 1
        assert "a" not in self.graph.vertices
        assert deleted_data == "Vertex a data"
        assert len(self.graph.edges) == 0

    def test_delete_vertex_with_connected_edges(self):
        """
        Test deleting a vertex that is connected to multiple edges.
        All connected edges must be removed.
        """
        # Setup: Vertex 'a' connected to 'b' and 'c'
        self.graph.vertices["a"] = "Vertex a data"
        self.graph.vertices["b"] = "Vertex b data"
        self.graph.vertices["c"] = "Vertex c data"
        
        # Edges connected to 'a' (simulating the internal edge structure)
        # We assume edges are stored as tuples or objects that allow the internal check.
        # Edge 1: a -> b
        self.graph.edges.append({"u": "a", "v": "b", "key": 1})
        # Edge 2: c -> a
        self.graph.edges.append({"u": "c", "v": "a", "key": 2})
        # Edge 3: b -> c (unrelated edge)
        self.graph.edges.append({"u": "b", "v": "c", "key": 3})
        
        initial_vertex_count = len(self.graph.vertices)
        initial_edge_count = len(self.graph.edges)

        # Action
        deleted_data = self.graph.delete_vertex("a")

        # Assertions
        # 1. Vertex must be gone
        assert len(self.graph.vertices) == initial_vertex_count - 1
        assert "a" not in self.graph.vertices
        
        # 2. Edges connected to 'a' (Edge 1 and Edge 2) must be gone.
        # Edge 3 (b->c) must remain.
        expected_remaining_edges = 1
        assert len(self.graph.edges) == expected_remaining_edges
        
        # 3. Check that the returned data is correct
        assert deleted_data == "Vertex a data"

    def test_delete_vertex_complex_graph(self):
        """
        Test deletion in a larger, more complex graph structure.
        """
        # Setup
        self.graph.vertices = {"A": 1, "B": 2, "C": 3, "D": 4}
        
        # Edges:
        # 1. A -- B
        self.graph.edges.append({"u": "A", "v": "B", "key": 1})
        # 2. A -- C
        self.graph.edges.append({"u": "A", "v": "C", "key": 2})
        # 3. B -- D (not connected to A)
        self.graph.edges.append({"u": "B", "v": "D", "key": 3})
        # 4. C -- D (not connected to A)
        self.graph.edges.append({"u": "C", "v": "D", "key": 4})
        
        initial_vertex_count = 4
        initial_edge_count = 4
        
        # Action: Delete 'A'
        deleted_data = self.graph.delete_vertex("A")
        
        # Assertions
        # 1. Vertex count
        assert len(self.graph.vertices) == initial_vertex_count - 1
        assert "A" not in self.graph.vertices
        assert deleted_data == 1
        
        # 2. Edge count: Edges 1 and 2 should be removed (A--B, A--C). Edges 3 and 4 should remain.
        assert len(self.graph.edges) == 2
        
        # Verify remaining edges are the ones not connected to A
        remaining_keys = [e['key'] for e in self.graph.edges]
        assert 3 in remaining_keys
        assert 4 in remaining_keys
        assert 1 not in remaining_keys
        assert 2 not in remaining_keys
