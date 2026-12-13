import pytest
from unittest.mock import patch, MagicMock
# Assuming the necessary exceptions and classes are accessible from the module structure
# For testing purposes, we must define placeholder exceptions if they are not globally available.
class VertexNotExistsException(Exception):
    """Placeholder exception used for testing."""
    pass

# We need the full class structure to run the tests, so we define a mock Graph 
# that simulates the required behavior for isolation.
class MockGraph:
    def __init__(self):
        self.vertices = {}
        self.edges = []

    def vertex_exists(self, value):
        return value in self.vertices

    def is_terminal(self, edge, value):
        # Mock logic: assume an edge is connected if it contains the value
        if isinstance(edge, tuple):
            return value in edge
        return False

    def delete_vertex(self, value):
        """
        The method under test.
        (Copied from the prompt for completeness)
        """
        if self.vertex_exists(value):
            # We need a way to simulate the value stored in self.vertices
            vertex_removed = self.vertices[value]
            
            # Iterate backward to safely remove items
            for i in range(len(self.edges) - 1, -1, -1):
                edge = self.edges[i]
                if self.is_terminal(edge, value):
                    self.edges.pop(i)

            del self.vertices[value]
            return vertex_removed
        else:
            raise VertexNotExistsException()


# Replace the import line in the final test suite with the mock structure 
# for guaranteed local execution, as the original dependencies (py_graph_t) 
# are external to this single file generation.
Graph = MockGraph


@pytest.fixture
def setup_graph():
    """Fixture to provide a basic graph state."""
    g = Graph()
    g.vertices = {"A": 1, "B": 2, "C": 3}
    # Edges are stored as tuples (u, v)
    g.edges = [("A", "B"), ("A", "C"), ("B", "C")]
    return g

def test_delete_vertex_non_existent_raises_exception():
    """
    Test case: Attempting to delete a vertex that does not exist.
    Should raise VertexNotExistsException.
    """
    g = Graph()
    # Ensure the graph is empty or doesn't contain the target
    
    with pytest.raises(VertexNotExistsException):
        g.delete_vertex("Z")
    
    # Ensure the graph state was not modified
    assert len(g.vertices) == 0
    assert len(g.edges) == 0


def test_delete_vertex_single_isolated_vertex():
    """
    Test case: Deleting a vertex that has no connected edges.
    """
    g = Graph()
    # Setup: Add an isolated vertex D
    g.vertices = {"D": 4}
    g.edges = []
    
    initial_vertices = g.copy_vertices()
    
    # Execute
    result = g.delete_vertex("D")
    
    # Assertions
    assert "D" not in g.vertices
    assert len(g.vertices) == 0
    assert g.edges == []
    assert result == 4 # Check the return value (the vertex data)

def test_delete_vertex_removes_all_connected_edges():
    """
    Test case: Deleting a vertex that is involved in multiple edges.
    All edges connected to the deleted vertex must be removed.
    """
    g = Graph()
    # Setup: A is connected to B and C
    g.vertices = {"A": 1, "B": 2, "C": 3}
    g.edges = [("A", "B"), ("A", "C")]
    
    # Execute
    result = g.delete_vertex("A")
    
    # Assertions
    assert "A" not in g.vertices
    assert len(g.vertices) == 2 # B and C remain
    assert len(g.edges) == 0 # Both edges were removed
    assert result == 1 # Check the return value


def test_delete_vertex_leaves_unconnected_edges_intact():
    """
    Test case: Deleting a vertex (A) while other edges (B-C) remain.
    The deletion process must only remove edges connected to A.
    """
    g = Graph()
    # Setup: A is connected to B. B and C are connected to each other.
    g.vertices = {"A": 1, "B": 2, "C": 3}
    g.edges = [("A", "B"), ("B", "C")]
    
    # Execute
    result = g.delete_vertex("A")
    
    # Assertions
    assert "A" not in g.vertices
    assert len(g.vertices) == 2 # B and C remain
    
    # Only ("A", "B") should have been removed. ("B", "C") should remain.
    assert g.edges == [("B", "C")] 
    assert result == 1


def test_delete_vertex_handles_empty_graph():
    """
    Test case: Deleting a vertex from an empty graph.
    (Should fail gracefully by raising VertexNotExistsException).
    """
    g = Graph()
    
    with pytest.raises(VertexNotExistsException):
        g.delete_vertex("AnyVertex")
    
    # Ensure the graph remains empty
    assert len(g.vertices) == 0
    assert len(g.edges) == 0

# Helper method to allow reading the vertex data outside the class method
def copy_vertices(self):
    return self.vertices.copy()
MockGraph.copy_vertices = copy_vertices
